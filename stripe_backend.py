"""
First Page Strategy - Stripe Payment Backend
Handles: Checkout session creation, webhooks, customer portal
"""

import os
import sqlite3
import stripe
from datetime import datetime
from flask import Flask, request, jsonify, redirect, send_from_directory
from functools import wraps

# =============================================================================
# CONFIGURATION
# =============================================================================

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
app.config['DATABASE'] = os.environ.get('DATABASE_PATH', '/tmp/first_page_strategy.db')

# =============================================================================
# DATABASE HELPERS
# =============================================================================

def get_db():
    import sqlite3
    db = getattr(app, '_database', None)
    if db is None:
        db = app._database = sqlite3.connect(app.config['DATABASE'])
        db.row_factory = sqlite3.Row
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(app, '_database', None)
    if db is not None:
        db.close()

def init_db():
    db = get_db()
    db.execute('''
        CREATE TABLE IF NOT EXISTS clients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            first_name TEXT,
            last_name TEXT,
            email TEXT UNIQUE,
            subscription_tier TEXT,
            monthly_retainer REAL,
            start_date TEXT,
            created_at TEXT,
            updated_at TEXT
        )
    ''')
    db.commit()

# =============================================================================
# STRIPE CHECKOUT SESSION
# =============================================================================

@app.route('/create-checkout-session', methods=['POST'])
def create_checkout_session():
    """Create a Stripe Checkout session for subscription."""
    try:
        data = request.get_json() or {}
        plan = data.get('plan', 'starter')
        
        price_data = PRICES.get(plan, PRICES['starter'])
        
        checkout_session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=[{
                'price_data': {
                    'currency': 'usd',
                    'product_data': {
                        'name': price_data['name'],
                        'description': price_data['description'],
                    },
                    'unit_amount': price_data['amount'],
                },
                'quantity': 1,
            }],
            mode='subscription',
            success_url=DOMAIN + '/success.html?session_id={CHECKOUT_SESSION_ID}',
            cancel_url=DOMAIN + '/checkout.html',
            metadata={'plan': plan}
        )
        return jsonify({'url': checkout_session.url})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# =============================================================================
# PACKAGE CHECKOUT (one-time payment)
# =============================================================================

@app.route('/create-package-checkout', methods=['POST'])
def create_package_checkout():
    """Create a Stripe Checkout session for a social media engagement package (one-time payment)."""
    try:
        data = request.get_json() or {}
        package_type = data.get('package_type', '').strip()
        package_name = data.get('package_name', '').strip()
        amount = data.get('amount', 0)

        if not package_type or not package_name or not amount:
            return jsonify({'error': 'Missing required fields: package_type, package_name, amount'}), 400

        amount_cents = int(float(amount) * 100)
        if amount_cents <= 0:
            return jsonify({'error': 'Invalid amount'}), 400

        checkout_session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=[{
                'price_data': {
                    'currency': 'usd',
                    'product_data': {
                        'name': package_name,
                        'description': f'Social media engagement — {package_type}',
                    },
                    'unit_amount': amount_cents,
                },
                'quantity': 1,
            }],
            mode='payment',
            success_url=DOMAIN + '/package-success.html?session_id={CHECKOUT_SESSION_ID}',
            cancel_url=DOMAIN + '/packages.html',
            metadata={
                'purchase_type': 'package',
                'package_type': package_type,
                'package_name': package_name,
            }
        )
        return jsonify({'url': checkout_session.url})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# =============================================================================
# STRIPE WEBHOOK
# =============================================================================

@app.route('/webhook', methods=['POST'])
def webhook():
    """Handle Stripe webhook events."""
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
        metadata = session.get('metadata', {})
        purchase_type = metadata.get('purchase_type', '')

        if purchase_type == 'package':
            # One-time package purchase
            package_type = metadata.get('package_type', '')
            package_name = metadata.get('package_name', '')
            customer_details = session.get('customer_details') or {}
            email = customer_details.get('email', '') or session.get('customer_email', '')
            amount_total = session.get('amount_total', 0)
            print(f"Package purchased: {package_name} ({package_type}) by {email} for ${amount_total/100:.2f}")
        else:
            # Subscription purchase
            customer_id = session.get('customer')
            email = session.get('customer_email')
            plan = metadata.get('plan', 'starter')
            subscription_id = session.get('subscription')

            if customer_id and email:
                try:
                    init_db()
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

    return jsonify({'status': 'success'})

def add_client_from_stripe(customer_id, email, plan, subscription_id):
    """Create client record when subscription is confirmed via webhook."""
    db = get_db()
    now = datetime.now().isoformat()
    
    # Extract name from Stripe customer data
    try:
        customer = stripe.Customer.retrieve(customer_id)
        name = customer.get('name', '')
    except:
        name = ''
    
    name_parts = name.split(' ', 1) if name else ['', '']
    first_name = name_parts[0] if len(name_parts) > 0 else ''
    last_name = name_parts[1] if len(name_parts) > 1 else ''
    
    tier_map = {'starter': 'starter', 'professional': 'professional', 'enterprise': 'enterprise'}
    tier = tier_map.get(plan, 'starter')
    amount = PRICES.get(plan, {}).get('amount', 49900) / 100
    
    db.execute('''
        INSERT OR REPLACE INTO clients (first_name, last_name, email, subscription_tier, monthly_retainer, start_date, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (first_name, last_name, email, tier, amount, now, now, now))
    db.commit()

# =============================================================================
# STATIC FILES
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

@app.route('/pricing.html')
def pricing():
    return send_from_directory('.', 'pricing.html')

@app.route('/packages.html')
def packages():
    return send_from_directory('.', 'packages.html')

@app.route('/package-success.html')
def package_success():
    return send_from_directory('.', 'package_success.html')

# =============================================================================
# STRIPE CONFIG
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
