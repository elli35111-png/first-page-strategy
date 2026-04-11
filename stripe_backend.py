"""
First Page Strategy - Stripe Payment Backend
Handles: Checkout session creation, webhooks, customer portal
"""

import os
import sqlite3
import stripe
from datetime import datetime
from flask import Flask, request, jsonify, redirect, send_from_directory

# =============================================================================
# CONFIGURATION
# =============================================================================

# Load from environment variables (set these on Render.com)
stripe.api_key = os.environ.get('STRIPE_SECRET_KEY', '')
STRIPE_WEBHOOK_SECRET = os.environ.get('STRIPE_WEBHOOK_SECRET', '')
STRIPE_PUBLISHABLE_KEY = os.environ.get('STRIPE_PUBLISHABLE_KEY', '')

# Your domain
DOMAIN = os.environ.get('DOMAIN', 'https://firstpagestrategy.com')

# Pricing - must match Stripe Dashboard Price IDs
PRICES = {
    'starter': {
        'name': 'Starter Plan',
        'amount': 49900,  # $499/month (in cents)
        'description': '4 articles/month, LinkedIn/blog, basic SEO, 1 revision cycle'
    },
    'professional': {
        'name': 'Professional Plan',
        'amount': 99900,  # $999/month
        'description': '8 articles/month, multi-platform, advanced SEO, 48hr turnaround, monthly call'
    },
    'enterprise': {
        'name': 'Enterprise Plan',
        'amount': 199900,  # $1,999/month
        'description': '12 articles/month, guest posts, dedicated strategist, 24hr turnaround'
    }
}

# =============================================================================
# FLASK APP
# =============================================================================

app = Flask(__name__)
app.config['DATABASE'] = os.path.expanduser('~/first_page_strategy/pipeline.db')

# =============================================================================
# DATABASE HELPERS
# =============================================================================

def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(app.config['DATABASE'])
        db.row_factory = sqlite3.Row
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

def add_client_from_stripe(customer_id, email, plan, subscription_id):
    """Create client record when subscription is confirmed via webhook."""
    db = get_db()
    cursor = db.cursor()
    now = datetime.now().isoformat()
    
    # Extract name from Stripe customer data
    customer = stripe.Customer.retrieve(customer_id)
    name = customer.get('name', '')
    name_parts = name.split(' ', 1) if name else ['', '']
    first_name = name_parts[0] if len(name_parts) > 0 else ''
    last_name = name_parts[1] if len(name_parts) > 1 else ''
    
    # Map plan to subscription tier
    tier_map = {
        'starter': 'starter',
        'professional': 'professional',
        'enterprise': 'enterprise'
    }
    tier = tier_map.get(plan, 'starter')
    amount = PRICES.get(plan, {}).get('amount', 49900) / 100
    
    cursor.execute('''
        INSERT INTO clients (first_name, last_name, email, subscription_tier, monthly_retainer, start_date, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (first_name, last_name, email, tier, amount, now, now, now))
    
    db.commit()
    return cursor.lastrowid

# =============================================================================
# STRIPE CHECKOUT SESSION
# =============================================================================

@app.route('/create-checkout-session', methods=['POST'])
def create_checkout_session():
    """
    Create a Stripe Checkout session for subscription.
    Called from checkout.html when user clicks "Subscribe".
    
    Expected JSON body:
    {
        "plan": "professional",
        "email": "customer@example.com",
        "name": "John Doe"
    }
    """
    try:
        data = request.get_json()
        plan = data.get('plan', 'professional')
        email = data.get('email')
        name = data.get('name', '')
        
        if plan not in PRICES:
            return jsonify({'error': 'Invalid plan'}), 400
        
        price_info = PRICES[plan]
        
        # Create Stripe Checkout Session (redirect-based, not Elements)
        checkout_session = stripe.checkout.Session.create(
            mode='subscription',
            payment_method_types=['card'],
            customer_email=email if email else None,
            line_items=[{
                'price_data': {
                    'currency': 'usd',
                    'product_data': {
                        'name': f"First Page Strategy - {price_info['name']}",
                        'description': price_info['description'],
                    },
                    'unit_amount': price_info['amount'],
                    'recurring': {
                        'interval': 'month'
                    }
                },
                'quantity': 1,
            }],
            success_url=f"{DOMAIN}/success.html?session_id={{CHECKOUT_SESSION_ID}}",
            cancel_url=f"{DOMAIN}/checkout.html?cancelled=true",
            metadata={
                'plan': plan,
                'customer_name': name
            },
            subscription_data={
                'metadata': {
                    'plan': plan
                }
            }
        )
        
        return jsonify({'url': checkout_session.url})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# =============================================================================
# CUSTOMER PORTAL
# =============================================================================

@app.route('/customer-portal', methods=['POST'])
def customer_portal():
    """
    Redirect to Stripe Customer Portal for subscription management.
    Body: { "customer_id": "cus_xxx" }
    """
    try:
        data = request.get_json()
        customer_id = data.get('customer_id')
        
        if not customer_id:
            return jsonify({'error': 'Missing customer_id'}), 400
        
        session = stripe.billing_portal.Session.create(
            customer=customer_id,
            return_url=f"{DOMAIN}/"
        )
        
        return jsonify({'url': session.url})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# =============================================================================
# WEBHOOK HANDLER
# =============================================================================

@app.route('/webhook', methods=['POST'])
def webhook():
    """
    Handle Stripe webhook events.
    - checkout.session.completed: Create client record
    - customer.subscription.updated/deleted: Update subscription status
    """
    payload = request.data
    sig_header = request.headers.get('Stripe-Signature')
    
    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, STRIPE_WEBHOOK_SECRET
        )
    except ValueError:
        return jsonify({'error': 'Invalid payload'}), 400
    except stripe.error.SignatureVerificationError:
        return jsonify({'error': 'Invalid signature'}), 400
    
    # Handle events
    if event['type'] == 'checkout.session.completed':
        session = event['data']['object']
        customer_id = session.get('customer')
        email = session.get('customer_email')
        plan = session.get('metadata', {}).get('plan', 'starter')
        subscription_id = session.get('subscription')
        
        if customer_id and email:
            # Create client in CRM
            try:
                add_client_from_stripe(customer_id, email, plan, subscription_id)
                print(f"Client created: {email} - {plan}")
            except Exception as e:
                print(f"Error creating client: {e}")
    
    elif event['type'] == 'customer.subscription.updated':
        subscription = event['data']['object']
        print(f"Subscription updated: {subscription.id}")
    
    elif event['type'] == 'customer.subscription.deleted':
        subscription = event['data']['object']
        print(f"Subscription cancelled: {subscription.id}")
        # Could mark client as inactive here
    
    return jsonify({'status': 'success'})

# =============================================================================
# STATIC FILES (for success/cancel pages)
# =============================================================================

@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/checkout.html')
def checkout():
    return send_from_directory('.', 'checkout.html')

@app.route('/success.html')
def success():
    return send_from_directory('.', 'success.html')

# =============================================================================
# GET STRIPE CONFIG (for frontend)
# =============================================================================

@app.route('/stripe-config')
def get_stripe_config():
    """Return publishable key to frontend."""
    return jsonify({
        'publishable_key': STRIPE_PUBLISHABLE_KEY
    })

# =============================================================================
# RUN
# =============================================================================

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)