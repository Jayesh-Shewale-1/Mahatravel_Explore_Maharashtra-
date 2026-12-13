import os
import random
import string
from functools import wraps
from datetime import datetime, date
from flask import (
    Flask, render_template, request, redirect, url_for,
    flash, session, jsonify, abort
)
from werkzeug.security import generate_password_hash, check_password_hash
from config import Config
import database
from supabase_client import supabase_client

app = Flask(__name__)
app.config.from_object(Config)

# Ensure database tables exist
with app.app_context():
    database.init_db()

# -------------------------------------------------------------
# Context Processor & Decorators
# -------------------------------------------------------------
@app.context_processor
def inject_global_data():
    """Inject common variables into all templates."""
    current_user = None
    if 'user_id' in session:
        conn = database.get_db_connection()
        current_user = conn.execute(
            "SELECT id, name, email, phone, role FROM users WHERE id = ?",
            (session['user_id'],)
        ).fetchone()
        conn.close()

    # Get categories list for nav
    categories = ['Fort', 'Temple', 'Hill Station', 'City', 'Beach', 'Caves']
    return {
        'current_user': current_user,
        'categories': categories,
        'current_year': datetime.now().year,
        'min_date': date.today().strftime('%Y-%m-%d')
    }

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('login', next=request.url))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Admin authentication required.', 'danger')
            return redirect(url_for('login', next=request.url))
        if session.get('user_role') != 'admin':
            flash('Access denied. Administrator privileges required.', 'danger')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

def generate_booking_reference():
    """Generate a unique booking reference like MT-2026-X8B9K"""
    random_str = ''.join(random.choices(string.ascii_uppercase + string.digits, k=5))
    return f"MT-2026-{random_str}"

# -------------------------------------------------------------
# Public Pages
# -------------------------------------------------------------
@app.route('/')
@app.route('/home')
def home():
    """Homepage: presents login page first if visitor is not logged in and not in guest mode."""
    if 'user_id' not in session and not session.get('guest_mode'):
        return redirect(url_for('login'))

    conn = database.get_db_connection()
    
    # Featured destinations (top 6)
    featured_destinations = conn.execute(
        "SELECT * FROM destinations WHERE featured = 1 LIMIT 6"
    ).fetchall()

    # All destinations for quick search dropdown
    all_destinations = conn.execute(
        "SELECT id, name, category, location, estimated_price FROM destinations ORDER BY name ASC"
    ).fetchall()

    # Featured packages with destination details
    featured_packages = conn.execute("""
        SELECT p.*, d.name AS destination_name, d.image AS destination_image, d.location AS destination_location
        FROM packages p
        JOIN destinations d ON p.destination_id = d.id
        WHERE p.package_type = 'Deluxe' OR p.package_type = 'Standard'
        ORDER BY p.price ASC
        LIMIT 6
    """).fetchall()

    # Testimonials
    testimonials = conn.execute(
        "SELECT * FROM testimonials ORDER BY id DESC LIMIT 4"
    ).fetchall()

    # Quick Stats
    total_destinations = conn.execute("SELECT COUNT(*) FROM destinations").fetchone()[0]
    total_packages = conn.execute("SELECT COUNT(*) FROM packages").fetchone()[0]
    total_bookings = conn.execute("SELECT COUNT(*) FROM bookings").fetchone()[0]

    conn.close()

    return render_template(
        'index.html',
        featured_destinations=featured_destinations,
        all_destinations=all_destinations,
        featured_packages=featured_packages,
        testimonials=testimonials,
        stats={
            'destinations': total_destinations,
            'packages': total_packages,
            'bookings': total_bookings + 1250, # realistic social proof counter
            'rating': "4.9★"
        }
    )

@app.route('/index')
def index():
    """Alias for homepage navigation."""
    return home()

@app.route('/guest')
def guest_mode():
    """Allow visitors to explore Maharashtra in guest mode."""
    session['guest_mode'] = True
    session.pop('user_id', None)
    flash('Welcome! Exploring MahaTravel in Guest Mode. Sign in anytime to book and save your trips.', 'info')
    return redirect(url_for('home'))

@app.route('/demo-login/<role>')
def demo_login(role):
    """1-Click instant login for fast testing."""
    conn = database.get_db_connection()
    if role == 'admin':
        user = conn.execute("SELECT * FROM users WHERE role = 'admin' LIMIT 1").fetchone()
    else:
        user = conn.execute("SELECT * FROM users WHERE role = 'customer' LIMIT 1").fetchone()
    conn.close()

    if user:
        session['user_id'] = user['id']
        session['user_name'] = user['name']
        session['user_email'] = user['email']
        session['user_role'] = user['role']
        session.pop('guest_mode', None)
        flash(f"Signed in successfully as {user['name']} ({user['role'].capitalize()})!", 'success')
        if user['role'] == 'admin':
            return redirect(url_for('admin_dashboard'))
        return redirect(url_for('home'))

    flash('Demo account not found.', 'danger')
    return redirect(url_for('login'))

@app.route('/destinations')
def destinations():
    """Explore and filter all tourist destinations."""
    search_query = request.args.get('search', '').strip()
    category = request.args.get('category', '').strip()
    max_price = request.args.get('budget', '').strip()
    sort_by = request.args.get('sort', 'default').strip()

    conn = database.get_db_connection()
    query = "SELECT * FROM destinations WHERE 1=1"
    params = []

    if search_query:
        query += " AND (name LIKE ? OR location LIKE ? OR description LIKE ?)"
        like_term = f"%{search_query}%"
        params.extend([like_term, like_term, like_term])

    if category and category != 'All':
        query += " AND category = ?"
        params.append(category)

    if max_price and max_price.isdigit():
        query += " AND estimated_price <= ?"
        params.append(float(max_price))

    if sort_by == 'price_low':
        query += " ORDER BY estimated_price ASC"
    elif sort_by == 'price_high':
        query += " ORDER BY estimated_price DESC"
    elif sort_by == 'name_asc':
        query += " ORDER BY name ASC"
    else:
        query += " ORDER BY featured DESC, id ASC"

    destinations_list = conn.execute(query, params).fetchall()

    # Category counts for filter badges
    category_counts = {}
    cats = conn.execute("SELECT category, COUNT(*) as cnt FROM destinations GROUP BY category").fetchall()
    for c in cats:
        category_counts[c['category']] = c['cnt']

    conn.close()

    return render_template(
        'destinations.html',
        destinations=destinations_list,
        search_query=search_query,
        selected_category=category,
        max_price=max_price,
        sort_by=sort_by,
        category_counts=category_counts,
        total_found=len(destinations_list)
    )

@app.route('/destinations/<int:dest_id>')
def destination_details(dest_id):
    """Destination details page with packages and booking CTA."""
    conn = database.get_db_connection()
    destination = conn.execute("SELECT * FROM destinations WHERE id = ?", (dest_id,)).fetchone()
    
    if not destination:
        conn.close()
        flash('Destination not found.', 'danger')
        return redirect(url_for('destinations'))

    packages = conn.execute(
        "SELECT * FROM packages WHERE destination_id = ? ORDER BY price ASC",
        (dest_id,)
    ).fetchall()

    # Similar destinations in the same category
    similar_destinations = conn.execute(
        "SELECT * FROM destinations WHERE category = ? AND id != ? LIMIT 3",
        (destination['category'], dest_id)
    ).fetchall()

    conn.close()

    return render_template(
        'destination_details.html',
        destination=destination,
        packages=packages,
        similar_destinations=similar_destinations
    )

@app.route('/packages')
def packages():
    """Catalog of all tour packages."""
    category_filter = request.args.get('category', '').strip()
    
    conn = database.get_db_connection()
    query = """
        SELECT p.*, d.name AS destination_name, d.location AS destination_location, 
               d.category AS destination_category, d.image AS destination_image
        FROM packages p
        JOIN destinations d ON p.destination_id = d.id
        WHERE 1=1
    """
    params = []

    if category_filter and category_filter != 'All':
        query += " AND d.category = ?"
        params.append(category_filter)

    query += " ORDER BY p.price ASC"
    all_packages = conn.execute(query, params).fetchall()
    conn.close()

    return render_template(
        'packages.html',
        packages=all_packages,
        selected_category=category_filter
    )

@app.route('/about')
def about():
    """About MahaTravel page."""
    return render_template('about.html')

@app.route('/contact', methods=['GET', 'POST'])
def contact():
    """Contact page with form submission."""
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        phone = request.form.get('phone', '').strip()
        subject = request.form.get('subject', '').strip()
        message = request.form.get('message', '').strip()

        if not name or not email or not subject or not message:
            flash('Please fill in all required fields.', 'danger')
            return redirect(url_for('contact'))

        conn = database.get_db_connection()
        conn.execute("""
            INSERT INTO contact_messages (name, email, phone, subject, message)
            VALUES (?, ?, ?, ?, ?)
        """, (name, email, phone, subject, message))
        conn.commit()
        conn.close()

        # Real-time synchronization with Supabase Backend
        supabase_client.save_contact_inquiry(name, email, phone, subject, message)

        flash('Thank you for contacting MahaTravel! Your inquiry has been saved to our database and our travel expert will respond within 24 hours.', 'success')
        return redirect(url_for('contact'))

    return render_template('contact.html')

@app.route('/faq')
def faq():
    """FAQ section."""
    return render_template('faq.html')

@app.route('/terms')
def terms():
    """Terms and Conditions."""
    return render_template('terms.html')

@app.route('/privacy')
def privacy():
    """Privacy Policy."""
    return render_template('privacy.html')

# -------------------------------------------------------------
# User Authentication Routes
# -------------------------------------------------------------
@app.route('/register', methods=['GET', 'POST'])
def register():
    """Customer registration."""
    if 'user_id' in session:
        return redirect(url_for('index'))

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        phone = request.form.get('phone', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')

        # Basic validations
        if not name or not email or not password:
            flash('Name, email, and password are required.', 'danger')
            return render_template('register.html')

        if len(password) < 6:
            flash('Password must be at least 6 characters long.', 'danger')
            return render_template('register.html')

        if password != confirm_password:
            flash('Passwords do not match.', 'danger')
            return render_template('register.html')

        conn = database.get_db_connection()
        existing_user = conn.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone()
        if existing_user:
            conn.close()
            flash('An account with this email address already exists. Please log in.', 'warning')
            return redirect(url_for('login'))

        password_hash = generate_password_hash(password)
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO users (name, email, phone, password_hash, role)
            VALUES (?, ?, ?, ?, 'customer')
        """, (name, email, phone, password_hash))
        conn.commit()
        new_user_id = cursor.lastrowid
        conn.close()

        # Real-time synchronization with Supabase Backend
        supabase_client.save_user({
            'name': name,
            'email': email,
            'phone': phone,
            'password_hash': password_hash,
            'role': 'customer'
        })

        # Log the user in
        session['user_id'] = new_user_id
        session['user_name'] = name
        session['user_email'] = email
        session['user_role'] = 'customer'

        flash(f'Welcome to MahaTravel, {name}! Your account has been created successfully.', 'success')
        next_page = request.args.get('next')
        return redirect(next_page or url_for('home'))

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """User and Admin login."""
    if 'user_id' in session:
        if session.get('user_role') == 'admin':
            return redirect(url_for('admin_dashboard'))
        return redirect(url_for('home'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        remember = request.form.get('remember')

        conn = database.get_db_connection()
        user = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        conn.close()

        if user and check_password_hash(user['password_hash'], password):
            session.permanent = bool(remember)
            session['user_id'] = user['id']
            session['user_name'] = user['name']
            session['user_email'] = user['email']
            session['user_role'] = user['role']
            session.pop('guest_mode', None)

            flash(f"Welcome back, {user['name']}!", 'success')
            
            next_page = request.args.get('next')
            if next_page:
                return redirect(next_page)
            if user['role'] == 'admin':
                return redirect(url_for('admin_dashboard'))
            return redirect(url_for('home'))
        else:
            flash('Invalid email or password. Please try again.', 'danger')

    return render_template('login.html')

@app.route('/logout')
def logout():
    """Clear session and redirect to login page first."""
    session.clear()
    flash('You have been logged out safely. Please sign in to continue.', 'info')
    return redirect(url_for('login'))

@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    """User profile management."""
    conn = database.get_db_connection()
    user = conn.execute("SELECT * FROM users WHERE id = ?", (session['user_id'],)).fetchone()

    if request.method == 'POST':
        action = request.form.get('action')
        
        if action == 'update_info':
            name = request.form.get('name', '').strip()
            phone = request.form.get('phone', '').strip()
            if not name:
                flash('Name cannot be empty.', 'danger')
            else:
                conn.execute(
                    "UPDATE users SET name = ?, phone = ? WHERE id = ?",
                    (name, phone, session['user_id'])
                )
                conn.commit()
                session['user_name'] = name
                flash('Profile updated successfully!', 'success')
                
        elif action == 'change_password':
            old_pass = request.form.get('old_password', '')
            new_pass = request.form.get('new_password', '')
            confirm_pass = request.form.get('confirm_password', '')

            if not check_password_hash(user['password_hash'], old_pass):
                flash('Current password incorrect.', 'danger')
            elif len(new_pass) < 6:
                flash('New password must be at least 6 characters.', 'danger')
            elif new_pass != confirm_pass:
                flash('New passwords do not match.', 'danger')
            else:
                new_hash = generate_password_hash(new_pass)
                conn.execute(
                    "UPDATE users SET password_hash = ? WHERE id = ?",
                    (new_hash, session['user_id'])
                )
                conn.commit()
                flash('Password changed successfully!', 'success')

        user = conn.execute("SELECT * FROM users WHERE id = ?", (session['user_id'],)).fetchone()

    # User booking statistics
    booking_count = conn.execute(
        "SELECT COUNT(*) FROM bookings WHERE user_id = ?",
        (session['user_id'],)
    ).fetchone()[0]

    conn.close()
    return render_template('profile.html', user=user, booking_count=booking_count)

# -------------------------------------------------------------
# Trip Booking Workflow
# -------------------------------------------------------------
@app.route('/book', methods=['GET', 'POST'])
def book():
    """Trip booking form and processing."""
    conn = database.get_db_connection()

    if request.method == 'POST':
        dest_id = request.form.get('destination_id')
        pkg_id = request.form.get('package_id')
        travel_date_str = request.form.get('travel_date')
        num_travellers = request.form.get('number_of_travellers', 1)
        contact_name = request.form.get('contact_name', '').strip()
        contact_email = request.form.get('contact_email', '').strip().lower()
        contact_phone = request.form.get('contact_phone', '').strip()
        special_requests = request.form.get('special_requests', '').strip()

        # Validations
        if not dest_id or not pkg_id or not travel_date_str or not contact_name or not contact_email or not contact_phone:
            flash('Please fill in all required booking information.', 'danger')
            return redirect(request.url)

        try:
            num_travellers = max(1, int(num_travellers))
        except ValueError:
            num_travellers = 1

        # Fetch package details to compute total
        package = conn.execute("SELECT * FROM packages WHERE id = ?", (pkg_id,)).fetchone()
        destination = conn.execute("SELECT * FROM destinations WHERE id = ?", (dest_id,)).fetchone()

        if not package or not destination:
            conn.close()
            flash('Selected destination or package is invalid.', 'danger')
            return redirect(url_for('destinations'))

        # Calculate total price
        base_amount = package['price'] * num_travellers
        gst = round(base_amount * 0.05, 2)  # 5% Tourism GST
        total_amount = round(base_amount + gst, 2)

        # Check or handle user account
        user_id = session.get('user_id')
        if not user_id:
            # Check if user with this email already exists
            user = conn.execute("SELECT id FROM users WHERE email = ?", (contact_email,)).fetchone()
            if user:
                user_id = user['id']
            else:
                # Create a guest customer account automatically
                random_pw = generate_password_hash('MahaTravel@2026')
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO users (name, email, phone, password_hash, role)
                    VALUES (?, ?, ?, ?, 'customer')
                """, (contact_name, contact_email, contact_phone, random_pw))
                conn.commit()
                user_id = cursor.lastrowid

        booking_ref = generate_booking_reference()

        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO bookings (
                booking_reference, user_id, destination_id, package_id,
                travel_date, number_of_travellers, total_amount,
                contact_name, contact_email, contact_phone,
                special_requests, booking_status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Confirmed')
        """, (
            booking_ref, user_id, dest_id, pkg_id,
            travel_date_str, num_travellers, total_amount,
            contact_name, contact_email, contact_phone,
            special_requests
        ))
        conn.commit()
        conn.close()

        # Real-time synchronization with Supabase Backend
        supabase_client.save_booking({
            'booking_reference': booking_ref,
            'destination_id': dest_id,
            'destination_name': destination['name'],
            'package_id': pkg_id,
            'package_name': package['package_name'],
            'travel_date': travel_date_str,
            'number_of_travellers': num_travellers,
            'total_amount': total_amount,
            'contact_name': contact_name,
            'contact_email': contact_email,
            'contact_phone': contact_phone,
            'special_requests': special_requests,
            'booking_status': 'Confirmed'
        })

        # If user wasn't logged in, log them in for instant voucher access
        if 'user_id' not in session:
            session['user_id'] = user_id
            session['user_name'] = contact_name
            session['user_email'] = contact_email
            session['user_role'] = 'customer'

        flash(f'Trip booking successful! Reference ID: {booking_ref}', 'success')
        return redirect(url_for('booking_confirmation', ref=booking_ref))

    # GET Request
    selected_dest_id = request.args.get('dest_id', type=int)
    selected_pkg_id = request.args.get('package_id', type=int)

    destinations_list = conn.execute(
        "SELECT id, name, location, estimated_price, image FROM destinations ORDER BY name ASC"
    ).fetchall()

    packages_list = conn.execute("""
        SELECT p.*, d.name AS destination_name
        FROM packages p
        JOIN destinations d ON p.destination_id = d.id
        ORDER BY p.destination_id ASC, p.price ASC
    """).fetchall()

    # If user is logged in, grab their info
    user_info = None
    if 'user_id' in session:
        user_info = conn.execute("SELECT * FROM users WHERE id = ?", (session['user_id'],)).fetchone()

    conn.close()

    return render_template(
        'booking.html',
        destinations=destinations_list,
        packages=packages_list,
        selected_dest_id=selected_dest_id,
        selected_pkg_id=selected_pkg_id,
        user_info=user_info
    )

@app.route('/booking/confirmation/<ref>')
def booking_confirmation(ref):
    """Booking confirmation and printable voucher."""
    conn = database.get_db_connection()
    booking = conn.execute("""
        SELECT b.*, 
               d.name AS destination_name, d.location AS destination_location, d.image AS destination_image,
               p.package_name, p.duration AS package_duration, p.inclusions AS package_inclusions, p.price AS package_price
        FROM bookings b
        JOIN destinations d ON b.destination_id = d.id
        JOIN packages p ON b.package_id = p.id
        WHERE b.booking_reference = ?
    """, (ref,)).fetchone()
    conn.close()

    if not booking:
        flash('Booking reference not found.', 'danger')
        return redirect(url_for('index'))

    return render_template('booking_confirmation.html', booking=booking)

@app.route('/my-bookings')
@login_required
def my_bookings():
    """Customer booking history."""
    conn = database.get_db_connection()
    bookings_list = conn.execute("""
        SELECT b.*, 
               d.name AS destination_name, d.location AS destination_location, d.image AS destination_image,
               p.package_name, p.duration AS package_duration
        FROM bookings b
        JOIN destinations d ON b.destination_id = d.id
        JOIN packages p ON b.package_id = p.id
        WHERE b.user_id = ?
        ORDER BY b.created_at DESC
    """, (session['user_id'],)).fetchall()
    conn.close()

    return render_template('my_bookings.html', bookings=bookings_list)

@app.route('/booking/cancel/<int:booking_id>', methods=['POST'])
@login_required
def cancel_booking(booking_id):
    """Allow customer or admin to cancel a booking."""
    conn = database.get_db_connection()
    booking = conn.execute("SELECT * FROM bookings WHERE id = ?", (booking_id,)).fetchone()

    if not booking:
        conn.close()
        flash('Booking not found.', 'danger')
        return redirect(url_for('my_bookings'))

    # Ensure user owns booking or is admin
    if booking['user_id'] != session['user_id'] and session.get('user_role') != 'admin':
        conn.close()
        flash('Unauthorized action.', 'danger')
        return redirect(url_for('my_bookings'))

    conn.execute("UPDATE bookings SET booking_status = 'Cancelled' WHERE id = ?", (booking_id,))
    conn.commit()
    conn.close()

    flash(f"Booking {booking['booking_reference']} has been cancelled.", 'info')
    if session.get('user_role') == 'admin':
        return redirect(url_for('admin_dashboard'))
    return redirect(url_for('my_bookings'))

# -------------------------------------------------------------
# AJAX API for Dynamic Booking Dropdowns
# -------------------------------------------------------------
@app.route('/api/packages/<int:dest_id>')
def api_packages(dest_id):
    """Returns packages for a given destination in JSON format."""
    conn = database.get_db_connection()
    packages = conn.execute(
        "SELECT id, package_name, duration, price, inclusions, package_type FROM packages WHERE destination_id = ? ORDER BY price ASC",
        (dest_id,)
    ).fetchall()
    conn.close()

    pkgs_json = [
        {
            'id': p['id'],
            'name': p['package_name'],
            'duration': p['duration'],
            'price': p['price'],
            'inclusions': p['inclusions'],
            'type': p['package_type']
        }
        for p in packages
    ]
    return jsonify({'packages': pkgs_json})

# -------------------------------------------------------------
# Admin Dashboard & Management
# -------------------------------------------------------------
@app.route('/admin')
@admin_required
def admin_dashboard():
    """Admin dashboard overview and controls."""
    conn = database.get_db_connection()

    total_customers = conn.execute("SELECT COUNT(*) FROM users WHERE role = 'customer'").fetchone()[0]
    total_bookings = conn.execute("SELECT COUNT(*) FROM bookings").fetchone()[0]
    pending_bookings = conn.execute("SELECT COUNT(*) FROM bookings WHERE booking_status = 'Pending'").fetchone()[0]
    confirmed_bookings = conn.execute("SELECT COUNT(*) FROM bookings WHERE booking_status = 'Confirmed'").fetchone()[0]
    completed_bookings = conn.execute("SELECT COUNT(*) FROM bookings WHERE booking_status = 'Completed'").fetchone()[0]
    total_revenue = conn.execute(
        "SELECT COALESCE(SUM(total_amount), 0) FROM bookings WHERE booking_status IN ('Confirmed', 'Completed')"
    ).fetchone()[0]

    # All Bookings
    bookings = conn.execute("""
        SELECT b.*, 
               u.name AS user_name, u.email AS user_email,
               d.name AS destination_name, 
               p.package_name
        FROM bookings b
        JOIN users u ON b.user_id = u.id
        JOIN destinations d ON b.destination_id = d.id
        JOIN packages p ON b.package_id = p.id
        ORDER BY b.created_at DESC
    """).fetchall()

    # All Destinations
    destinations = conn.execute("""
        SELECT d.*, COUNT(p.id) AS package_count
        FROM destinations d
        LEFT JOIN packages p ON d.id = p.destination_id
        GROUP BY d.id
        ORDER BY d.id DESC
    """).fetchall()

    # All Packages
    packages = conn.execute("""
        SELECT p.*, d.name AS destination_name
        FROM packages p
        JOIN destinations d ON p.destination_id = d.id
        ORDER BY d.name ASC, p.price ASC
    """).fetchall()

    # Customers
    customers = conn.execute("""
        SELECT u.*, COUNT(b.id) AS booking_count
        FROM users u
        LEFT JOIN bookings b ON u.id = b.user_id
        WHERE u.role = 'customer'
        GROUP BY u.id
        ORDER BY u.created_at DESC
    """).fetchall()

    # Contact Messages
    messages = conn.execute("SELECT * FROM contact_messages ORDER BY created_at DESC").fetchall()

    conn.close()

    return render_template(
        'admin_dashboard.html',
        stats={
            'customers': total_customers,
            'bookings': total_bookings,
            'pending': pending_bookings,
            'confirmed': confirmed_bookings,
            'completed': completed_bookings,
            'revenue': total_revenue
        },
        bookings=bookings,
        destinations=destinations,
        packages=packages,
        customers=customers,
        messages=messages,
        supabase_url=Config.SUPABASE_URL,
        supabase_enabled=Config.SUPABASE_ENABLED
    )

# --- Admin Destination CRUD ---
@app.route('/admin/destinations/add', methods=['GET', 'POST'])
@admin_required
def admin_add_destination():
    """Add a new tourist destination."""
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        location = request.form.get('location', '').strip()
        category = request.form.get('category', '').strip()
        description = request.form.get('description', '').strip()
        image = request.form.get('image', '').strip() or '/static/images/default.jpg'
        estimated_price = request.form.get('estimated_price', 0)
        best_time = request.form.get('best_time_to_visit', '').strip()
        highlights = request.form.get('highlights', '').strip()
        duration_hint = request.form.get('duration_hint', '2 Days / 1 Night').strip()
        featured = 1 if request.form.get('featured') else 0

        if not name or not location or not category or not description:
            flash('Name, location, category, and description are required.', 'danger')
            return render_template('admin_destination_form.html', destination=None, action='Add')

        conn = database.get_db_connection()
        conn.execute("""
            INSERT INTO destinations (name, location, category, description, image, estimated_price, best_time_to_visit, highlights, duration_hint, featured)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (name, location, category, description, image, float(estimated_price), best_time, highlights, duration_hint, featured))
        conn.commit()
        conn.close()

        flash(f'Destination "{name}" added successfully!', 'success')
        return redirect(url_for('admin_dashboard') + '#destinations')

    return render_template('admin_destination_form.html', destination=None, action='Add')

@app.route('/admin/destinations/edit/<int:dest_id>', methods=['GET', 'POST'])
@admin_required
def admin_edit_destination(dest_id):
    """Edit an existing tourist destination."""
    conn = database.get_db_connection()
    destination = conn.execute("SELECT * FROM destinations WHERE id = ?", (dest_id,)).fetchone()

    if not destination:
        conn.close()
        flash('Destination not found.', 'danger')
        return redirect(url_for('admin_dashboard'))

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        location = request.form.get('location', '').strip()
        category = request.form.get('category', '').strip()
        description = request.form.get('description', '').strip()
        image = request.form.get('image', '').strip() or destination['image']
        estimated_price = request.form.get('estimated_price', 0)
        best_time = request.form.get('best_time_to_visit', '').strip()
        highlights = request.form.get('highlights', '').strip()
        duration_hint = request.form.get('duration_hint', '2 Days / 1 Night').strip()
        featured = 1 if request.form.get('featured') else 0

        conn.execute("""
            UPDATE destinations
            SET name = ?, location = ?, category = ?, description = ?, image = ?,
                estimated_price = ?, best_time_to_visit = ?, highlights = ?, duration_hint = ?, featured = ?
            WHERE id = ?
        """, (name, location, category, description, image, float(estimated_price), best_time, highlights, duration_hint, featured, dest_id))
        conn.commit()
        conn.close()

        flash(f'Destination "{name}" updated successfully!', 'success')
        return redirect(url_for('admin_dashboard') + '#destinations')

    conn.close()
    return render_template('admin_destination_form.html', destination=destination, action='Edit')

@app.route('/admin/destinations/delete/<int:dest_id>', methods=['POST'])
@admin_required
def admin_delete_destination(dest_id):
    """Delete a destination and related packages/bookings."""
    conn = database.get_db_connection()
    destination = conn.execute("SELECT name FROM destinations WHERE id = ?", (dest_id,)).fetchone()
    if destination:
        conn.execute("DELETE FROM destinations WHERE id = ?", (dest_id,))
        conn.commit()
        flash(f'Destination "{destination["name"]}" deleted successfully.', 'success')
    conn.close()
    return redirect(url_for('admin_dashboard') + '#destinations')

# --- Admin Package CRUD ---
@app.route('/admin/packages/add', methods=['GET', 'POST'])
@admin_required
def admin_add_package():
    """Add a new travel package."""
    conn = database.get_db_connection()
    destinations = conn.execute("SELECT id, name FROM destinations ORDER BY name ASC").fetchall()

    if request.method == 'POST':
        destination_id = request.form.get('destination_id')
        package_name = request.form.get('package_name', '').strip()
        duration = request.form.get('duration', '').strip()
        price = request.form.get('price', 0)
        inclusions = request.form.get('inclusions', '').strip()
        package_type = request.form.get('package_type', 'Standard')
        highlights = request.form.get('highlights', '').strip()

        if not destination_id or not package_name or not duration or not price:
            flash('Destination, package name, duration, and price are required.', 'danger')
        else:
            conn.execute("""
                INSERT INTO packages (destination_id, package_name, duration, price, inclusions, package_type, highlights)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (destination_id, package_name, duration, float(price), inclusions, package_type, highlights))
            conn.commit()
            conn.close()
            flash(f'Package "{package_name}" created successfully!', 'success')
            return redirect(url_for('admin_dashboard') + '#packages')

    conn.close()
    return render_template('admin_package_form.html', package=None, destinations=destinations, action='Add')

@app.route('/admin/packages/edit/<int:pkg_id>', methods=['GET', 'POST'])
@admin_required
def admin_edit_package(pkg_id):
    """Edit a travel package."""
    conn = database.get_db_connection()
    package = conn.execute("SELECT * FROM packages WHERE id = ?", (pkg_id,)).fetchone()
    destinations = conn.execute("SELECT id, name FROM destinations ORDER BY name ASC").fetchall()

    if not package:
        conn.close()
        flash('Package not found.', 'danger')
        return redirect(url_for('admin_dashboard') + '#packages')

    if request.method == 'POST':
        destination_id = request.form.get('destination_id')
        package_name = request.form.get('package_name', '').strip()
        duration = request.form.get('duration', '').strip()
        price = request.form.get('price', 0)
        inclusions = request.form.get('inclusions', '').strip()
        package_type = request.form.get('package_type', 'Standard')
        highlights = request.form.get('highlights', '').strip()

        conn.execute("""
            UPDATE packages
            SET destination_id = ?, package_name = ?, duration = ?, price = ?, inclusions = ?, package_type = ?, highlights = ?
            WHERE id = ?
        """, (destination_id, package_name, duration, float(price), inclusions, package_type, highlights, pkg_id))
        conn.commit()
        conn.close()
        flash(f'Package "{package_name}" updated successfully!', 'success')
        return redirect(url_for('admin_dashboard') + '#packages')

    conn.close()
    return render_template('admin_package_form.html', package=package, destinations=destinations, action='Edit')

@app.route('/admin/packages/delete/<int:pkg_id>', methods=['POST'])
@admin_required
def admin_delete_package(pkg_id):
    """Delete a package."""
    conn = database.get_db_connection()
    conn.execute("DELETE FROM packages WHERE id = ?", (pkg_id,))
    conn.commit()
    conn.close()
    flash('Package deleted successfully.', 'success')
    return redirect(url_for('admin_dashboard') + '#packages')

# --- Admin Booking Status Update ---
@app.route('/admin/bookings/status/<int:booking_id>', methods=['POST'])
@admin_required
def admin_update_booking_status(booking_id):
    """Update status of a customer booking (Pending, Confirmed, Cancelled, Completed)."""
    new_status = request.form.get('status')
    if new_status in ['Pending', 'Confirmed', 'Cancelled', 'Completed']:
        conn = database.get_db_connection()
        booking = conn.execute("SELECT booking_reference FROM bookings WHERE id = ?", (booking_id,)).fetchone()
        conn.execute("UPDATE bookings SET booking_status = ? WHERE id = ?", (new_status, booking_id))
        conn.commit()
        conn.close()

        # Sync to Supabase Backend
        if booking:
            supabase_client.update_booking_status(booking['booking_reference'], new_status)

        flash(f'Booking status updated to "{new_status}".', 'success')
    else:
        flash('Invalid booking status.', 'danger')
    return redirect(url_for('admin_dashboard') + '#bookings')

@app.route('/admin/messages/delete/<int:msg_id>', methods=['POST'])
@admin_required
def admin_delete_message(msg_id):
    """Delete a contact message."""
    conn = database.get_db_connection()
    conn.execute("DELETE FROM contact_messages WHERE id = ?", (msg_id,))
    conn.commit()
    conn.close()
    flash('Contact message removed.', 'info')
    return redirect(url_for('admin_dashboard') + '#messages')

# -------------------------------------------------------------
# Error Handlers
# -------------------------------------------------------------
@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_server_error(e):
    return render_template('500.html'), 500

if __name__ == '__main__':
    # Initialize database on startup
    database.init_db()
    print(" * MahaTravel Explore Maharashtra server running on http://127.0.0.1:5000")
    app.run(host='0.0.0.0', port=5000, debug=True)
