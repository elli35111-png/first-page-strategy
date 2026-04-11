"""
First Page Strategy - Lead Pipeline and CRM System
A complete pipeline management system for tracking leads through stages to clients.
"""

import sqlite3
from datetime import datetime, timedelta
from flask import Flask, render_template, request, redirect, url_for, g
import os

DATABASE = os.path.expanduser('~/first_page_strategy/pipeline.db')
app = Flask(__name__)
app.config['DATABASE'] = DATABASE

# ============================================================================
# DATABASE SCHEMA AND INITIALIZATION
# ============================================================================

def get_db():
    """Get database connection for current request context."""
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
    return db

@app.teardown_appcontext
def close_connection(exception):
    """Close database connection at end of request."""
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

def init_db():
    """Initialize the database with required tables."""
    with app.app_context():
        db = get_db()
        cursor = db.cursor()
        
        # Create leads table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS leads (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                first_name TEXT NOT NULL,
                last_name TEXT NOT NULL,
                email TEXT NOT NULL,
                phone TEXT,
                company TEXT,
                source TEXT NOT NULL CHECK(source IN ('lead_magnet', 'referral', 'cold')),
                stage TEXT NOT NULL DEFAULT 'lead' CHECK(stage IN ('lead', 'qualified', 'proposal', 'contract', 'client')),
                estimated_value REAL DEFAULT 0,
                notes TEXT,
                follow_up_date TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                converted_to_client_id INTEGER
            )
        ''')
        
        # Create clients table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS clients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                first_name TEXT NOT NULL,
                last_name TEXT NOT NULL,
                email TEXT NOT NULL,
                phone TEXT,
                company TEXT,
                subscription_tier TEXT NOT NULL CHECK(subscription_tier IN ('starter', 'professional', 'enterprise')),
                monthly_retainer REAL NOT NULL DEFAULT 0,
                start_date TEXT NOT NULL,
                notes TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        ''')
        
        # Create content_calendar table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS content_calendar (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                client_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                content_type TEXT NOT NULL CHECK(content_type IN ('blog_post', 'social_media', 'video', 'newsletter', 'case_study', 'whitepaper')),
                description TEXT,
                due_date TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending' CHECK(status IN ('pending', 'in_progress', 'review', 'completed', 'cancelled')),
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                FOREIGN KEY (client_id) REFERENCES clients(id) ON DELETE CASCADE
            )
        ''')
        
        # Create deliverables table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS deliverables (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                client_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                description TEXT,
                due_date TEXT,
                status TEXT NOT NULL DEFAULT 'pending' CHECK(status IN ('pending', 'in_progress', 'delivered', 'approved')),
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                FOREIGN KEY (client_id) REFERENCES clients(id) ON DELETE CASCADE
            )
        ''')
        
        db.commit()
        print("Database initialized successfully.")

# ============================================================================
# LEAD CRUD FUNCTIONS
# ============================================================================

def add_lead(first_name, last_name, email, phone, company, source, estimated_value=0, notes='', follow_up_date=None):
    """Add a new lead to the pipeline."""
    db = get_db()
    cursor = db.cursor()
    now = datetime.now().isoformat()
    
    follow_up = follow_up_date if follow_up_date else (datetime.now() + timedelta(days=7)).strftime('%Y-%m-%d')
    
    cursor.execute('''
        INSERT INTO leads (first_name, last_name, email, phone, company, source, estimated_value, notes, follow_up_date, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (first_name, last_name, email, phone, company, source, estimated_value, notes, follow_up, now, now))
    
    db.commit()
    return cursor.lastrowid

def update_lead(lead_id, **kwargs):
    """Update a lead's information."""
    db = get_db()
    cursor = db.cursor()
    
    allowed_fields = ['first_name', 'last_name', 'email', 'phone', 'company', 'source', 'stage', 'estimated_value', 'notes', 'follow_up_date']
    updates = []
    values = []
    
    for field, value in kwargs.items():
        if field in allowed_fields:
            updates.append(f"{field} = ?")
            values.append(value)
    
    if not updates:
        return False
    
    updates.append("updated_at = ?")
    values.append(datetime.now().isoformat())
    values.append(lead_id)
    
    cursor.execute(f"UPDATE leads SET {', '.join(updates)} WHERE id = ?", values)
    db.commit()
    return cursor.rowcount > 0

def get_leads(stage=None, source=None):
    """Retrieve leads, optionally filtered by stage and/or source."""
    db = get_db()
    cursor = db.cursor()
    
    query = "SELECT * FROM leads WHERE converted_to_client_id IS NULL"
    params = []
    
    if stage:
        query += " AND stage = ?"
        params.append(stage)
    
    if source:
        query += " AND source = ?"
        params.append(source)
    
    query += " ORDER BY follow_up_date ASC, created_at DESC"
    
    cursor.execute(query, params)
    return cursor.fetchall()

def get_lead_by_id(lead_id):
    """Get a single lead by ID."""
    db = get_db()
    cursor = db.cursor()
    cursor.execute("SELECT * FROM leads WHERE id = ?", (lead_id,))
    return cursor.fetchone()

def convert_to_client(lead_id, subscription_tier='starter', monthly_retainer=0):
    """Convert a lead to a client."""
    db = get_db()
    cursor = db.cursor()
    now = datetime.now().isoformat()
    
    # Get the lead data
    lead = get_lead_by_id(lead_id)
    if not lead:
        return None
    
    # Create the client
    cursor.execute('''
        INSERT INTO clients (first_name, last_name, email, phone, company, subscription_tier, monthly_retainer, start_date, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        lead['first_name'], lead['last_name'], lead['email'], lead['phone'],
        lead['company'], subscription_tier, monthly_retainer, now, now, now
    ))
    
    client_id = cursor.lastrowid
    
    # Mark lead as converted
    cursor.execute("UPDATE leads SET converted_to_client_id = ?, stage = 'client', updated_at = ? WHERE id = ?", 
                   (client_id, now, lead_id))
    
    db.commit()
    return client_id

def delete_lead(lead_id):
    """Delete a lead."""
    db = get_db()
    cursor = db.cursor()
    cursor.execute("DELETE FROM leads WHERE id = ?", (lead_id,))
    db.commit()
    return cursor.rowcount > 0

# ============================================================================
# CLIENT CRUD FUNCTIONS
# ============================================================================

def add_client(first_name, last_name, email, phone, company, subscription_tier, monthly_retainer, notes=''):
    """Add a new client."""
    db = get_db()
    cursor = db.cursor()
    now = datetime.now().isoformat()
    
    cursor.execute('''
        INSERT INTO clients (first_name, last_name, email, phone, company, subscription_tier, monthly_retainer, notes, start_date, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (first_name, last_name, email, phone, company, subscription_tier, monthly_retainer, notes, now, now, now))
    
    db.commit()
    return cursor.lastrowid

def get_clients(subscription_tier=None):
    """Retrieve all clients, optionally filtered by subscription tier."""
    db = get_db()
    cursor = db.cursor()
    
    if subscription_tier:
        cursor.execute("SELECT * FROM clients WHERE subscription_tier = ? ORDER BY created_at DESC", (subscription_tier,))
    else:
        cursor.execute("SELECT * FROM clients ORDER BY created_at DESC")
    
    return cursor.fetchall()

def get_client_by_id(client_id):
    """Get a single client by ID."""
    db = get_db()
    cursor = db.cursor()
    cursor.execute("SELECT * FROM clients WHERE id = ?", (client_id,))
    return cursor.fetchone()

def update_client(client_id, **kwargs):
    """Update a client's information."""
    db = get_db()
    cursor = db.cursor()
    
    allowed_fields = ['first_name', 'last_name', 'email', 'phone', 'company', 'subscription_tier', 'monthly_retainer', 'notes']
    updates = []
    values = []
    
    for field, value in kwargs.items():
        if field in allowed_fields:
            updates.append(f"{field} = ?")
            values.append(value)
    
    if not updates:
        return False
    
    updates.append("updated_at = ?")
    values.append(datetime.now().isoformat())
    values.append(client_id)
    
    cursor.execute(f"UPDATE clients SET {', '.join(updates)} WHERE id = ?", values)
    db.commit()
    return cursor.rowcount > 0

def update_subscription(client_id, subscription_tier, monthly_retainer):
    """Update a client's subscription tier and monthly retainer."""
    return update_client(client_id, subscription_tier=subscription_tier, monthly_retainer=monthly_retainer)

def delete_client(client_id):
    """Delete a client and their associated content."""
    db = get_db()
    cursor = db.cursor()
    cursor.execute("DELETE FROM content_calendar WHERE client_id = ?", (client_id,))
    cursor.execute("DELETE FROM clients WHERE id = ?", (client_id,))
    db.commit()
    return True

# ============================================================================
# CONTENT CALENDAR FUNCTIONS
# ============================================================================

def add_content_item(client_id, title, content_type, description, due_date):
    """Add an item to the content calendar."""
    db = get_db()
    cursor = db.cursor()
    now = datetime.now().isoformat()
    
    cursor.execute('''
        INSERT INTO content_calendar (client_id, title, content_type, description, due_date, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (client_id, title, content_type, description, due_date, now, now))
    
    db.commit()
    return cursor.lastrowid

def get_client_content_calendar(client_id, status=None):
    """Get the content calendar for a specific client."""
    db = get_db()
    cursor = db.cursor()
    
    if status:
        cursor.execute('''
            SELECT * FROM content_calendar 
            WHERE client_id = ? AND status = ?
            ORDER BY due_date ASC
        ''', (client_id, status))
    else:
        cursor.execute('''
            SELECT * FROM content_calendar 
            WHERE client_id = ?
            ORDER BY due_date ASC
        ''', (client_id,))
    
    return cursor.fetchall()

def get_all_content_calendar(status=None):
    """Get all content calendar items across all clients."""
    db = get_db()
    cursor = db.cursor()
    
    if status:
        cursor.execute('''
            SELECT cc.*, c.company as client_company, c.first_name || ' ' || c.last_name as client_name
            FROM content_calendar cc
            JOIN clients c ON cc.client_id = c.id
            WHERE cc.status = ?
            ORDER BY cc.due_date ASC
        ''', (status,))
    else:
        cursor.execute('''
            SELECT cc.*, c.company as client_company, c.first_name || ' ' || c.last_name as client_name
            FROM content_calendar cc
            JOIN clients c ON cc.client_id = c.id
            ORDER BY cc.due_date ASC
        ''')
    
    return cursor.fetchall()

def update_content_status(content_id, status):
    """Update the status of a content item."""
    db = get_db()
    cursor = db.cursor()
    now = datetime.now().isoformat()
    
    cursor.execute("UPDATE content_calendar SET status = ?, updated_at = ? WHERE id = ?", 
                   (status, now, content_id))
    db.commit()
    return cursor.rowcount > 0

def delete_content_item(content_id):
    """Delete a content calendar item."""
    db = get_db()
    cursor = db.cursor()
    cursor.execute("DELETE FROM content_calendar WHERE id = ?", (content_id,))
    db.commit()
    return True

# ============================================================================
# DELIVERABLES FUNCTIONS
# ============================================================================

def add_deliverable(client_id, title, description, due_date):
    """Add a deliverable for a client."""
    db = get_db()
    cursor = db.cursor()
    now = datetime.now().isoformat()
    
    cursor.execute('''
        INSERT INTO deliverables (client_id, title, description, due_date, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (client_id, title, description, due_date, now, now))
    
    db.commit()
    return cursor.lastrowid

def get_client_deliverables(client_id):
    """Get all deliverables for a client."""
    db = get_db()
    cursor = db.cursor()
    cursor.execute("SELECT * FROM deliverables WHERE client_id = ? ORDER BY due_date ASC", (client_id,))
    return cursor.fetchall()

def update_deliverable_status(deliverable_id, status):
    """Update deliverable status."""
    db = get_db()
    cursor = db.cursor()
    now = datetime.now().isoformat()
    
    cursor.execute("UPDATE deliverables SET status = ?, updated_at = ? WHERE id = ?",
                   (status, now, deliverable_id))
    db.commit()
    return cursor.rowcount > 0

# ============================================================================
# PIPELINE STATS FUNCTIONS
# ============================================================================

def get_pipeline_stats():
    """Calculate comprehensive pipeline statistics."""
    db = get_db()
    cursor = db.cursor()
    
    stats = {}
    
    # Value by stage
    cursor.execute('''
        SELECT stage, COUNT(*) as count, COALESCE(SUM(estimated_value), 0) as total_value
        FROM leads
        WHERE converted_to_client_id IS NULL
        GROUP BY stage
    ''')
    stage_data = cursor.fetchall()
    stats['value_by_stage'] = {row['stage']: {'count': row['count'], 'value': row['total_value']} for row in stage_data}
    
    # Lead sources breakdown
    cursor.execute('''
        SELECT source, COUNT(*) as count
        FROM leads
        WHERE converted_to_client_id IS NULL
        GROUP BY source
    ''')
    stats['leads_by_source'] = {row['source']: row['count'] for row in cursor.fetchall()}
    
    # Total leads in pipeline
    cursor.execute("SELECT COUNT(*) as total FROM leads WHERE converted_to_client_id IS NULL")
    stats['total_leads'] = cursor.fetchone()['total']
    
    # Total pipeline value
    cursor.execute("SELECT COALESCE(SUM(estimated_value), 0) as total FROM leads WHERE converted_to_client_id IS NULL")
    stats['total_pipeline_value'] = cursor.fetchone()['total']
    
    # Follow-ups due today
    today = datetime.now().strftime('%Y-%m-%d')
    cursor.execute("SELECT COUNT(*) as count FROM leads WHERE follow_up_date = ? AND converted_to_client_id IS NULL", (today,))
    stats['follow_ups_due_today'] = cursor.fetchone()['count']
    
    # Overdue follow-ups
    cursor.execute("SELECT COUNT(*) as count FROM leads WHERE follow_up_date < ? AND converted_to_client_id IS NULL", (today,))
    stats['overdue_follow_ups'] = cursor.fetchone()['count']
    
    return stats

def get_conversion_rates():
    """Calculate lead to client conversion rates."""
    db = get_db()
    cursor = db.cursor()
    
    rates = {}
    
    # Overall conversion rate
    cursor.execute("SELECT COUNT(*) as total FROM leads")
    total_leads = cursor.fetchone()['total']
    
    cursor.execute("SELECT COUNT(*) as converted FROM leads WHERE converted_to_client_id IS NOT NULL")
    converted = cursor.fetchone()['converted']
    
    rates['overall'] = {
        'total_leads': total_leads,
        'converted': converted,
        'rate': (converted / total_leads * 100) if total_leads > 0 else 0
    }
    
    # Conversion rate by stage
    cursor.execute('''
        SELECT stage, COUNT(*) as count
        FROM leads
        WHERE converted_to_client_id IS NOT NULL
        GROUP BY stage
    ''')
    
    stage_leads = {}
    cursor.execute("SELECT stage, COUNT(*) as count FROM leads GROUP BY stage")
    for row in cursor.fetchall():
        stage_leads[row['stage']] = row['count']
    
    rates['by_stage'] = {}
    for stage in ['lead', 'qualified', 'proposal', 'contract']:
        cursor.execute(
            "SELECT COUNT(*) as count FROM leads WHERE stage = ? AND converted_to_client_id IS NOT NULL",
            (stage,)
        )
        converted = cursor.fetchone()['count']
        total = stage_leads.get(stage, 0)
        rates['by_stage'][stage] = {
            'converted': converted,
            'total': total,
            'rate': (converted / total * 100) if total > 0 else 0
        }
    
    # Conversion rate by source
    cursor.execute("SELECT source FROM leads GROUP BY source")
    rates['by_source'] = {}
    
    for row in cursor.fetchall():
        source = row['source']
        cursor.execute("SELECT COUNT(*) as count FROM leads WHERE source = ?", (source,))
        total = cursor.fetchone()['count']
        cursor.execute("SELECT COUNT(*) as count FROM leads WHERE source = ? AND converted_to_client_id IS NOT NULL", (source,))
        converted = cursor.fetchone()['count']
        rates['by_source'][source] = {
            'converted': converted,
            'total': total,
            'rate': (converted / total * 100) if total > 0 else 0
        }
    
    return rates

def get_monthly_revenue():
    """Calculate monthly revenue from active clients."""
    db = get_db()
    cursor = db.cursor()
    
    # Revenue by tier
    cursor.execute('''
        SELECT subscription_tier, COUNT(*) as client_count, SUM(monthly_retainer) as revenue
        FROM clients
        GROUP BY subscription_tier
    ''')
    
    revenue = {'by_tier': {}, 'total': 0, 'active_clients': 0}
    
    for row in cursor.fetchall():
        tier = row['subscription_tier']
        revenue['by_tier'][tier] = {
            'clients': row['client_count'],
            'revenue': row['revenue']
        }
        revenue['total'] += row['revenue']
        revenue['active_clients'] += row['client_count']
    
    # Monthly trend (last 6 months of new clients)
    revenue['recent_clients'] = []
    for i in range(6):
        month_start = datetime.now().replace(day=1) - timedelta(days=30 * i)
        month_end = month_start + timedelta(days=30)
        
        cursor.execute('''
            SELECT COUNT(*) as count, COALESCE(SUM(monthly_retainer), 0) as revenue
            FROM clients
            WHERE start_date >= ? AND start_date < ?
        ''', (month_start.isoformat(), month_end.isoformat()))
        
        row = cursor.fetchone()
        revenue['recent_clients'].append({
            'month': month_start.strftime('%B %Y'),
            'new_clients': row['count'],
            'new_revenue': row['revenue']
        })
    
    return revenue

def get_stage_value_summary():
    """Get a summary of value progression through stages."""
    db = get_db()
    cursor = db.cursor()
    
    cursor.execute('''
        SELECT 
            stage,
            COUNT(*) as lead_count,
            AVG(estimated_value) as avg_value,
            SUM(estimated_value) as total_value,
            MIN(estimated_value) as min_value,
            MAX(estimated_value) as max_value
        FROM leads
        WHERE converted_to_client_id IS NULL
        GROUP BY stage
        ORDER BY 
            CASE stage
                WHEN 'lead' THEN 1
                WHEN 'qualified' THEN 2
                WHEN 'proposal' THEN 3
                WHEN 'contract' THEN 4
            END
    ''')
    
    return [dict(row) for row in cursor.fetchall()]

# ============================================================================
# FLASK ROUTES
# ============================================================================

@app.route('/')
def index():
    """Dashboard overview."""
    stats = get_pipeline_stats()
    conversion_rates = get_conversion_rates()
    monthly_rev = get_monthly_revenue()
    
    return render_template('index.html', 
                         stats=stats, 
                         conversion_rates=conversion_rates,
                         monthly_revenue=monthly_rev)

@app.route('/leads')
def leads_list():
    """List all leads."""
    stage = request.args.get('stage')
    source = request.args.get('source')
    leads = get_leads(stage=stage, source=source)
    return render_template('leads.html', leads=leads, current_stage=stage, current_source=source)

@app.route('/leads/new', methods=['GET', 'POST'])
def new_lead():
    """Create a new lead."""
    if request.method == 'POST':
        add_lead(
            first_name=request.form['first_name'],
            last_name=request.form['last_name'],
            email=request.form['email'],
            phone=request.form.get('phone', ''),
            company=request.form.get('company', ''),
            source=request.form['source'],
            estimated_value=float(request.form.get('estimated_value', 0)),
            notes=request.form.get('notes', ''),
            follow_up_date=request.form.get('follow_up_date')
        )
        return redirect(url_for('leads_list'))
    
    return render_template('lead_form.html', action='new')

@app.route('/leads/<int:lead_id>')
def lead_detail(lead_id):
    """View lead details."""
    lead = get_lead_by_id(lead_id)
    if not lead:
        return redirect(url_for('leads_list'))
    return render_template('lead_detail.html', lead=lead)

@app.route('/leads/<int:lead_id>/edit', methods=['GET', 'POST'])
def edit_lead(lead_id):
    """Edit a lead."""
    lead = get_lead_by_id(lead_id)
    if not lead:
        return redirect(url_for('leads_list'))
    
    if request.method == 'POST':
        update_lead(lead_id, **{
            'first_name': request.form['first_name'],
            'last_name': request.form['last_name'],
            'email': request.form['email'],
            'phone': request.form.get('phone', ''),
            'company': request.form.get('company', ''),
            'source': request.form['source'],
            'stage': request.form['stage'],
            'estimated_value': float(request.form.get('estimated_value', 0)),
            'notes': request.form.get('notes', ''),
            'follow_up_date': request.form.get('follow_up_date')
        })
        return redirect(url_for('lead_detail', lead_id=lead_id))
    
    return render_template('lead_form.html', action='edit', lead=lead)

@app.route('/leads/<int:lead_id>/convert', methods=['GET', 'POST'])
def convert_lead(lead_id):
    """Convert a lead to a client."""
    lead = get_lead_by_id(lead_id)
    if not lead:
        return redirect(url_for('leads_list'))
    
    if request.method == 'POST':
        client_id = convert_to_client(
            lead_id,
            subscription_tier=request.form['subscription_tier'],
            monthly_retainer=float(request.form.get('monthly_retainer', 0))
        )
        if client_id:
            return redirect(url_for('client_detail', client_id=client_id))
    
    return render_template('convert_lead.html', lead=lead)

@app.route('/clients')
def clients_list():
    """List all clients."""
    tier = request.args.get('tier')
    clients = get_clients(subscription_tier=tier)
    return render_template('clients.html', clients=clients, current_tier=tier)

@app.route('/clients/new', methods=['GET', 'POST'])
def new_client():
    """Create a new client."""
    if request.method == 'POST':
        client_id = add_client(
            first_name=request.form['first_name'],
            last_name=request.form['last_name'],
            email=request.form['email'],
            phone=request.form.get('phone', ''),
            company=request.form.get('company', ''),
            subscription_tier=request.form['subscription_tier'],
            monthly_retainer=float(request.form.get('monthly_retainer', 0)),
            notes=request.form.get('notes', '')
        )
        return redirect(url_for('client_detail', client_id=client_id))
    
    return render_template('client_form.html', action='new')

@app.route('/clients/<int:client_id>')
def client_detail(client_id):
    """View client details."""
    client = get_client_by_id(client_id)
    if not client:
        return redirect(url_for('clients_list'))
    
    content_calendar = get_client_content_calendar(client_id)
    deliverables = get_client_deliverables(client_id)
    
    return render_template('client_detail.html', 
                         client=client, 
                         content_calendar=content_calendar,
                         deliverables=deliverables)

@app.route('/clients/<int:client_id>/edit', methods=['GET', 'POST'])
def edit_client(client_id):
    """Edit a client."""
    client = get_client_by_id(client_id)
    if not client:
        return redirect(url_for('clients_list'))
    
    if request.method == 'POST':
        update_client(client_id, **{
            'first_name': request.form['first_name'],
            'last_name': request.form['last_name'],
            'email': request.form['email'],
            'phone': request.form.get('phone', ''),
            'company': request.form.get('company', ''),
            'subscription_tier': request.form['subscription_tier'],
            'monthly_retainer': float(request.form.get('monthly_retainer', 0)),
            'notes': request.form.get('notes', '')
        })
        return redirect(url_for('client_detail', client_id=client_id))
    
    return render_template('client_form.html', action='edit', client=client)

@app.route('/clients/<int:client_id>/subscription', methods=['GET', 'POST'])
def client_subscription(client_id):
    """Update client subscription."""
    client = get_client_by_id(client_id)
    if not client:
        return redirect(url_for('clients_list'))
    
    if request.method == 'POST':
        update_subscription(
            client_id,
            subscription_tier=request.form['subscription_tier'],
            monthly_retainer=float(request.form.get('monthly_retainer', 0))
        )
        return redirect(url_for('client_detail', client_id=client_id))
    
    return render_template('subscription_form.html', client=client)

@app.route('/clients/<int:client_id>/content/new', methods=['GET', 'POST'])
def new_content_item(client_id):
    """Add content to client's calendar."""
    client = get_client_by_id(client_id)
    if not client:
        return redirect(url_for('clients_list'))
    
    if request.method == 'POST':
        add_content_item(
            client_id=client_id,
            title=request.form['title'],
            content_type=request.form['content_type'],
            description=request.form.get('description', ''),
            due_date=request.form['due_date']
        )
        return redirect(url_for('client_detail', client_id=client_id))
    
    return render_template('content_form.html', client=client, action='new')

@app.route('/content/<int:content_id>/status', methods=['POST'])
def update_content(content_id):
    """Update content item status."""
    status = request.form.get('status')
    if status:
        update_content_status(content_id, status)
    return redirect(request.referrer or url_for('index'))

@app.route('/calendar')
def calendar():
    """View all content calendar items."""
    status = request.args.get('status')
    items = get_all_content_calendar(status=status)
    return render_template('calendar.html', items=items, current_status=status)

@app.route('/stats')
def stats_page():
    """Detailed pipeline statistics."""
    stats = get_pipeline_stats()
    conversion_rates = get_conversion_rates()
    monthly_rev = get_monthly_revenue()
    stage_summary = get_stage_value_summary()
    
    return render_template('stats.html',
                         stats=stats,
                         conversion_rates=conversion_rates,
                         monthly_revenue=monthly_rev,
                         stage_summary=stage_summary)

if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='0.0.0.0', port=5000)
