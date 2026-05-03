
# Copyright (c) 2026 MadisonJade Pty Ltd. All rights reserved.
# FixMyNameOnline™ and First Page Strategy™ are trademarks of MadisonJade Pty Ltd.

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

# Pricing - dynamic Stripe Checkout products generated from this catalog
# Public FPS language stays authority/search visibility focused.
PRICES = {
    'authority_starter': {
        'name': 'First Page Strategy Authority Starter™',
        'amount': 99700,
        'currency': 'aud',
        'description': '1 authority article, 1 SocialCaster pack, 2 LinkedIn authority posts, basic search presence review'
    },
    'authority_growth': {
        'name': 'First Page Strategy Authority Growth™',
        'amount': 199700,
        'currency': 'aud',
        'description': '3 authority articles, 3 SocialCaster packs, 8 LinkedIn authority posts, monthly strategy call'
    },
    'authority_dominance': {
        'name': 'First Page Strategy Authority Dominance™',
        'amount': 499700,
        'currency': 'aud',
        'description': '8 authority articles, 8 SocialCaster packs, 16 LinkedIn authority posts, weekly strategy session'
    },
    'global_authority_network': {
        'name': 'First Page Strategy Global Authority Network™',
        'amount': 999700,
        'currency': 'aud',
        'description': 'Full authority footprint across search, social, and media with priority QC and weekly strategy'
    },
}

# Backward-compatible aliases for old checkout links.
PLAN_ALIASES = {
    'starter': 'authority_starter',
    'professional': 'authority_growth',
    'enterprise': 'authority_dominance',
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
        requested_plan = data.get('plan', 'authority_growth')
        plan = PLAN_ALIASES.get(requested_plan, requested_plan)
        price_data = PRICES.get(plan)
        if not price_data:
            return jsonify({'error': 'Invalid plan'}), 400

        checkout_session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=[{
                'price_data': {
                    'currency': price_data.get('currency', 'aud'),
                    'product_data': {
                        'name': price_data['name'],
                        'description': price_data['description'],
                        'metadata': {'plan': plan, 'brand': 'First Page Strategy'},
                    },
                    'unit_amount': int(price_data['amount']),
                    'recurring': {'interval': 'month'},
                },
                'quantity': 1,
            }],
            mode='subscription',
            success_url=DOMAIN + '/success.html?session_id={CHECKOUT_SESSION_ID}',
            cancel_url=DOMAIN + f'/checkout.html?plan={plan}',
            customer_email=data.get('email') or None,
            metadata={'plan': plan, 'requested_plan': requested_plan}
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
        customer_id = session.get('customer')
        email = session.get('customer_email')
        metadata = session.get('metadata', {})
        mode = session.get('mode', '')

        if mode == 'payment':
            # One-time package purchase
            package_type = metadata.get('package_type', '')
            package_name = metadata.get('package_name', '')
            amount_total = session.get('amount_total', 0)
            print(f"Package purchased: {package_name} ({package_type}) by {email} - ${amount_total/100:.2f}")
        else:
            # Subscription purchase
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
    
    plan = PLAN_ALIASES.get(plan, plan)
    tier = plan if plan in PRICES else 'authority_starter'
    amount = PRICES.get(tier, {}).get('amount', 99700) / 100
    
    db.execute('''
        INSERT OR REPLACE INTO clients (first_name, last_name, email, subscription_tier, monthly_retainer, start_date, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (first_name, last_name, email, tier, amount, now, now, now))
    db.commit()

# =============================================================================
# PACKAGE CHECKOUT (one-time payments for social media engagement)
# =============================================================================

PACKAGES = {
    'search_presence_audit': {
        'name': 'First Page Strategy Search Presence Audit™',
        'amount': 49700,
        'currency': 'aud',
        'description': 'Search result scan, positive/negative/neutral map, content gaps, 10 keyword opportunities, recommended package.'
    },
    'authority_foundation_sprint': {
        'name': 'First Page Strategy Authority Foundation Sprint™',
        'amount': 299700,
        'currency': 'aud',
        'description': '5-target keyword map, 2 authority articles, 2 SocialCaster packs, War Room plan, indexing checklist, 30-day action plan.'
    },
}

@app.route('/create-package-checkout', methods=['POST'])
def create_package_checkout():
    """Create a one-time Stripe Checkout session for a social media package."""
    try:
        data = request.get_json() or {}
        package_type = data.get('package_type', '')
        package_name = data.get('package_name', '')
        amount = data.get('amount', 0)

        # Validate against known packages if package_type provided
        if package_type and package_type in PACKAGES:
            pkg = PACKAGES[package_type]
            package_name = pkg['name']
            amount = pkg['amount']
            currency = pkg.get('currency', 'aud')
            description = pkg.get('description', '')
        else:
            return jsonify({'error': 'Invalid package'}), 400

        checkout_session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=[{
                'price_data': {
                    'currency': currency,
                    'product_data': {
                        'name': package_name,
                        'description': description,
                        'metadata': {'package_type': package_type, 'brand': 'First Page Strategy'},
                    },
                    'unit_amount': int(amount),
                },
                'quantity': 1,
            }],
            mode='payment',
            success_url=DOMAIN + '/package_success.html?session_id={CHECKOUT_SESSION_ID}',
            cancel_url=DOMAIN + '/packages.html',
            metadata={
                'package_type': package_type,
                'package_name': package_name,
            }
        )
        return jsonify({'url': checkout_session.url})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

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

@app.route('/package_success.html')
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
