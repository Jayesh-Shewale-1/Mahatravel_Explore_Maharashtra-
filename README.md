<<<<<<< HEAD
# MahaTravel – Explore Maharashtra 🚩

A modern, responsive, full-stack travel and tourism booking web platform designed for exploring Maharashtra's historic forts, revered temples, lush hill stations, coastal beaches, and ancient UNESCO caves.

---

## 🌟 Key Features

1. **Tourism Homepage**:
   - Hero banner with Maharashtra tourism visuals, royal blue, white, and warm saffron/orange color theme.
   - Quick destination search by name, category, and budget.
   - Maharashtra category pillars: Historical Forts, Holy Temples, Hill Stations, Coastal Beaches, Ancient Caves, and Heritage Cities.
   - Popular Destinations carousel with duration badges, price tags, and direct booking buttons.
   - Featured Travel Packages with detailed inclusions.
   - Verified stats banner (18+ destinations, 36+ packages, 10,000+ guided travelers).
   - "Why Choose Us" showcase and genuine customer reviews.

2. **Tourist Destinations Directory**:
   - Comprehensive directory of all 18 iconic destinations:
     - **Historical Forts**: Raigad Fort, Shivneri Fort, Sinhagad Fort, Pratapgad Fort, Lohagad Fort.
     - **Religious Places**: Trimbakeshwar Temple, Shirdi Sai Baba Temple, Bhimashankar Temple, Grishneshwar Temple.
     - **Cities & Tourist Places**: Nashik, Pune, Mumbai, Mahabaleshwar, Lonavala, Alibaug, Matheran, Ajanta Caves, Ellora Caves.
   - Real-time search by destination name or location.
   - Filter by category with item counts.
   - Filter by budget (Under ₹2,500, ₹4,000, ₹6,000, ₹10,000).
   - Sort by price (low to high, high to low) and alphabetical order.

3. **Destination Details & Tour Packages**:
   - High-definition gallery, location, and best season to visit.
   - In-depth history, culture, and points of interest.
   - Available tour packages for each destination with itemized inclusions (Hotels, Meals, AC Cab, Guides).
   - Travel tips, connectivity information from Pune & Mumbai, and packing guidelines.

4. **Trip Booking System**:
   - Interactive booking workflow with dynamic package updates via JSON API.
   - Live price calculator factoring package rates, traveler counts, and 5% Tourism GST.
   - Date picker with past date restrictions.
   - Generates unique booking reference ID (e.g. `MT-2026-X8B9K`).
   - Official Printable Travel Ticket Voucher (`@media print` supported).

5. **User Authentication & Profiles**:
   - User Registration & Login with secure password hashing (`werkzeug.security`).
   - Customer Profile page for updating details and changing passwords.
   - "My Bookings" page displaying real-time booking statuses (Confirmed, Pending, Completed, Cancelled).
   - Ability for customers to cancel bookings directly.

6. **Admin Dashboard (`/admin`)**:
   - Protected with administrator role checks.
   - Real-time KPI statistics: Total Bookings, Pending Bookings, Confirmed Bookings, Registered Customers, and Gross Revenue.
   - Full CRUD management for Destinations (Add, Edit, Delete).
   - Full CRUD management for Tour Packages (Add, Edit, Delete).
   - Status updater for customer bookings (Pending ➔ Confirmed ➔ Completed ➔ Cancelled).
   - Customer accounts directory and contact inquiries inbox.

7. **Additional Pages**:
   - About Us (MahaTravel history and heritage conservation).
   - Contact Us (Interactive form saving to database + Pune and Mumbai office contacts).
   - FAQ (Frequently Asked Questions on treks, darshan passes, and cancellations).
   - Terms of Service & Privacy Policy.
   - 404 & 500 error pages.

---

## 🛠️ Technology Stack

- **Frontend**: HTML5, CSS3, JavaScript (ES6+), Bootstrap 5.3, Font Awesome 6.5, Google Fonts (*Outfit* & *Plus Jakarta Sans*).
- **Backend**: Python Flask 3.x
- **Cloud Database (Supabase)**: Hosted Postgres backend with REST Data API, real-time sync for inquiries, bookings, users, and destinations.
- **Local Database (SQLite)**: Fallback high-speed local cache (`database/maharashtra_travel.db`).
- **Authentication**: Flask Sessions with secure SHA-256 password hashing.
- **Responsive Design**: Mobile, tablet, and desktop friendly.

---

## ⚡ Supabase Cloud Backend Configuration

- **Organization**: `Mahatravel_Website_Maharahstra` (`lujelbivaotcrpezdmhn`)
- **Project Name**: `mahatravel-backend`
- **Project ID**: `pgynfymixezvtzdnszru`
- **Region**: `ap-south-1` (Mumbai, India)
- **Status**: `ACTIVE_HEALTHY`
- **Project URL**: `https://pgynfymixezvtzdnszru.supabase.co`

### Synced Supabase Tables
1. `public.contact_messages`: Captures all customer inquiries from the Contact Us form in real-time.
2. `public.bookings`: Stores all trip reservations with booking reference numbers, passenger counts, and price breakdowns.
3. `public.users`: Stores customer registrations and accounts.
4. `public.destinations`: Seeded with all 18 Maharashtra destinations.
5. `public.packages`: Seeded with all 36 tour packages with indexed foreign keys and RLS enabled.

---

## 📂 Project Structure

```
MahaTravel/
├── app.py                      # Core Flask application and routes
├── config.py                   # Configuration and secret keys
├── database.py                 # SQLite database setup and seed data
├── requirements.txt            # Python dependencies
├── README.md                   # Documentation and execution guide
├── database/
│   └── maharashtra_travel.db   # SQLite database file (auto-generated)
├── static/
│   ├── css/
│   │   └── style.css           # Blue, white & orange responsive styling
│   ├── js/
│   │   └── script.js           # Live booking calculator & AJAX logic
│   └── images/                 # Destination imagery & fallbacks
└── templates/
    ├── base.html               # Master layout with navigation & footer
    ├── index.html              # Homepage
    ├── destinations.html       # Destination directory with search & filters
    ├── destination_details.html# Destination detail view with packages
    ├── packages.html           # Tour packages catalog
    ├── booking.html            # Trip reservation & live calculator
    ├── booking_confirmation.html # Confirmation & printable ticket voucher
    ├── my_bookings.html        # Customer booking history & cancellation
    ├── profile.html            # Customer profile & password management
    ├── login.html              # User & Admin login
    ├── register.html           # Customer registration
    ├── about.html              # About MahaTravel & Maharashtra heritage
    ├── contact.html            # Contact form & office locations
    ├── faq.html                # Frequently Asked Questions accordion
    ├── terms.html              # Terms of service
    ├── privacy.html            # Privacy policy
    ├── admin_dashboard.html    # Full Admin Operations Console
    ├── admin_destination_form.html # Add / Edit Destination form
    ├── admin_package_form.html # Add / Edit Tour Package form
    ├── 404.html                # Custom 404 error page
    └── 500.html                # Custom 500 error page
```

---

## 🚀 Installation & Local Execution (Windows / VS Code)

### Prerequisites
- Python 3.10+ installed on your system.

### Step 1: Open the Project in VS Code
Open VS Code and choose **File > Open Folder...**, then select the project folder:
```
c:\Users\HP\OneDrive\Desktop\Business Website
```

### Step 2: Install Dependencies (Optional/If required)
```powershell
pip install -r requirements.txt
```
*(Flask and Werkzeug are the only requirements; sqlite3 is built into Python).*

### Step 3: Run the Application
Open a terminal in VS Code (`Ctrl + ` ` ` or **Terminal > New Terminal**) and execute:
```powershell
python app.py
```

You will see:
```
 * MahaTravel Explore Maharashtra server running on http://127.0.0.1:5000
 * Running on http://127.0.0.1:5000 (Press CTRL+C to quit)
```

### Step 4: Open in Web Browser
Open your browser and navigate to:
```
http://127.0.0.1:5000
```
> **Note:** The **Login Page opens first** as the gateway to the platform. You can:
> 1. Click **"⚡ Customer"** for instant 1-click test login as Rajesh Patil.
> 2. Click **"⚡ Admin"** for instant 1-click test login to the Admin Dashboard.
> 3. Enter your own email & password.
> 4. Click **"Continue to Website as Guest →"** to explore freely without an account.

---

## 🔑 Default Login Credentials

### 1. Administrator Account:
- **Email:** `admin@mahatravel.com`
- **Password:** `Admin@123`
- *Access to Admin Dashboard at:* `http://127.0.0.1:5000/admin`

### 2. Demo Customer Account:
- **Email:** `customer@example.com`
- **Password:** `User@123`
- *Or register a new account on the `/register` page.*

---

## 📄 License
Crafted with pride for Maharashtra Tourism. All rights reserved.
=======
# Mahatravel_Explore_Maharashtra-
MahaTravel – Explore Maharashtra is a travel booking website that helps users discover and book trips to Maharashtra's famous forts, temples, cities, and tourist destinations.
>>>>>>> 6630e29992aac124deffabc45d9ac549d932e912
