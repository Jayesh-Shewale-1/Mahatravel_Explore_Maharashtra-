import sqlite3
import os
from werkzeug.security import generate_password_hash
from config import Config

def get_db_connection():
    """Create and return a database connection with dict-like row access."""
    db_path = Config.DATABASE
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    """Initialize database tables and seed initial data if empty."""
    conn = get_db_connection()
    cursor = conn.cursor()

    # 1. Users Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            phone TEXT,
            password_hash TEXT NOT NULL,
            role TEXT DEFAULT 'customer',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # 2. Destinations Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS destinations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            location TEXT NOT NULL,
            category TEXT NOT NULL,
            description TEXT NOT NULL,
            image TEXT NOT NULL,
            estimated_price REAL NOT NULL,
            best_time_to_visit TEXT NOT NULL,
            highlights TEXT,
            duration_hint TEXT DEFAULT '2 Days / 1 Night',
            featured INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # 3. Packages Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS packages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            destination_id INTEGER NOT NULL,
            package_name TEXT NOT NULL,
            duration TEXT NOT NULL,
            price REAL NOT NULL,
            inclusions TEXT NOT NULL,
            package_type TEXT DEFAULT 'Standard',
            highlights TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (destination_id) REFERENCES destinations(id) ON DELETE CASCADE
        )
    """)

    # 4. Bookings Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            booking_reference TEXT UNIQUE NOT NULL,
            user_id INTEGER NOT NULL,
            destination_id INTEGER NOT NULL,
            package_id INTEGER NOT NULL,
            travel_date TEXT NOT NULL,
            number_of_travellers INTEGER NOT NULL DEFAULT 1,
            total_amount REAL NOT NULL,
            contact_name TEXT,
            contact_email TEXT,
            contact_phone TEXT,
            special_requests TEXT,
            booking_status TEXT DEFAULT 'Pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (destination_id) REFERENCES destinations(id) ON DELETE CASCADE,
            FOREIGN KEY (package_id) REFERENCES packages(id) ON DELETE CASCADE
        )
    """)

    # 5. Contact Messages Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS contact_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT,
            subject TEXT NOT NULL,
            message TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # 6. Testimonials Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS testimonials (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            location TEXT NOT NULL,
            comment TEXT NOT NULL,
            rating INTEGER DEFAULT 5,
            avatar TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()

    # Seed Admin and Users if not exists
    cursor.execute("SELECT COUNT(*) FROM users")
    if cursor.fetchone()[0] == 0:
        admin_pass = generate_password_hash("Admin@123")
        user_pass = generate_password_hash("User@123")
        
        cursor.execute("""
            INSERT INTO users (name, email, phone, password_hash, role)
            VALUES (?, ?, ?, ?, ?)
        """, ("MahaTravel Administrator", "admin@mahatravel.com", "+91 8767626567", admin_pass, "admin"))

        cursor.execute("""
            INSERT INTO users (name, email, phone, password_hash, role)
            VALUES (?, ?, ?, ?, ?)
        """, ("Rajesh Patil", "customer@example.com", "+91 91234 56789", user_pass, "customer"))

        cursor.execute("""
            INSERT INTO users (name, email, phone, password_hash, role)
            VALUES (?, ?, ?, ?, ?)
        """, ("Sneha Deshmukh", "sneha.deshmukh@example.com", "+91 99887 76655", user_pass, "customer"))
        conn.commit()

    # Seed Destinations if not exists
    cursor.execute("SELECT COUNT(*) FROM destinations")
    if cursor.fetchone()[0] == 0:
        seed_destinations_and_packages(cursor)
        conn.commit()

        # Seed initial sample bookings for admin insights
        seed_sample_bookings(cursor)
        conn.commit()

        # Seed testimonials
        seed_testimonials(cursor)
        conn.commit()

    conn.close()

def seed_destinations_and_packages(cursor):
    """Seed all 18 destinations with packages."""
    destinations_data = [
        # --- HISTORICAL FORTS ---
        {
            "name": "Raigad Fort",
            "location": "Mahad, Raigad District",
            "category": "Fort",
            "description": "The capital of Chhatrapati Shivaji Maharaj's Maratha Empire. Situated atop the Sahyadri mountains at 820 meters, Raigad features the iconic Maha Darwaja, the royal coronation throne room (Raj Sabha), Nagarkhana, and Hirkani Bastion with sweeping views of the Western Ghats.",
            "image": "/static/images/raigad.jpg",
            "estimated_price": 3499,
            "best_time_to_visit": "October to March (Winter & Post-Monsoon)",
            "highlights": "Royal Throne Room, Maha Darwaja, Hirkani Bastion, Ropeway Ride, Samadhi of Shivaji Maharaj",
            "duration_hint": "2 Days / 1 Night",
            "featured": 1,
            "packages": [
                {
                    "name": "Raigad Royal Heritage Trek",
                    "duration": "2 Days / 1 Night",
                    "price": 3499,
                    "inclusions": "Ropeway Passes, Heritage Guided Walk, Tent Stay, Traditional Maharashtrian Meals (Pithla Bhakri), Transport from Pune/Mumbai",
                    "type": "Standard",
                    "highlights": "Sunrise from Takmak Tok, Audio-visual history session, Evening campfire"
                },
                {
                    "name": "Shivrajyabhishek VIP Experience",
                    "duration": "3 Days / 2 Nights",
                    "price": 5999,
                    "inclusions": "Private AC Cab, Luxury Heritage Resort Stay, Certified Historian Guide, All Gourmet Meals, VIP Temple Darshan",
                    "type": "Deluxe",
                    "highlights": "Exclusive sunrise photography walk, Maratha weaponry showcase, Traditional Lavani cultural night"
                }
            ]
        },
        {
            "name": "Shivneri Fort",
            "location": "Junnar, Pune District",
            "category": "Fort",
            "description": "The sacred birthplace of Chhatrapati Shivaji Maharaj. Built in a triangular shape, this formidable fort features seven grand entrance gates, Badami Talav, the Shivkunj memorial, and the temple of Goddess Shivai from whom Shivaji Maharaj got his name.",
            "image": "https://images.unsplash.com/photo-1627894006066-b45781a7b8e5?auto=format&fit=crop&w=1200&q=80",
            "estimated_price": 1999,
            "best_time_to_visit": "October to February",
            "highlights": "Birthplace Chamber, Shivai Temple, Seven Historic Gates, Badami Talav, Buddhist Rock Caves",
            "duration_hint": "1 Day / Weekend",
            "featured": 1,
            "packages": [
                {
                    "name": "Shiv Janmasthan Heritage Tour",
                    "duration": "1 Day (Full Day)",
                    "price": 1999,
                    "inclusions": "AC Bus Travel from Pune/Mumbai, Certified History Guide, Traditional Breakfast & Lunch, Mineral Water, Entry Passes",
                    "type": "Standard",
                    "highlights": "Detailed explanation of Junnar defense architecture, visit to ancient Buddhist cave complex"
                },
                {
                    "name": "Junnar Agro-Heritage & Fort Stay",
                    "duration": "2 Days / 1 Night",
                    "price": 4200,
                    "inclusions": "Agro-tourism Farmstay with Mango Orchards, Shivneri Fort Trek, Lenyadri Ashtavinayak Visit, All Meals, Campfire",
                    "type": "Deluxe",
                    "highlights": "Bullock cart rides, authentic rural cuisine, star-gazing session"
                }
            ]
        },
        {
            "name": "Sinhagad Fort",
            "location": "Haveli, Pune District",
            "category": "Fort",
            "description": "Perched on an isolated cliff of the Bhuleshwar range, Sinhagad (Lion's Fort) is legendary for the 1670 battle fought by Subedar Tanaji Malusare. Enjoy breathtaking panoramic views of Pune, cool breezes, and world-famous steaming hot Pithla-Bhakri, Kanda Bhajji, and Matka Dahi.",
            "image": "https://images.unsplash.com/photo-1600854584288-0f04c7bf95a4?auto=format&fit=crop&w=1200&q=80",
            "estimated_price": 1499,
            "best_time_to_visit": "July to February (Monsoon & Winter)",
            "highlights": "Tanaji Malusare Memorial, Kalyan Darwaja, Pune Viewpoint, Authentic Rural Delicacies, Wind Point",
            "duration_hint": "1 Day Trek",
            "featured": 1,
            "packages": [
                {
                    "name": "Sinhagad Dawn Trek & Culinary Trail",
                    "duration": "1 Day (Morning to Evening)",
                    "price": 1499,
                    "inclusions": "Pick and drop from Pune City, Trekking Guide, Unlimited Pithla Bhakri & Kanda Bhajji lunch, Matka Dahi, First Aid kit",
                    "type": "Standard",
                    "highlights": "Morning mist experience, Pune skyline panorama, Tanaji Malusare monument tribute"
                },
                {
                    "name": "Pune Forts Weekend Combo (Sinhagad + Rajgad)",
                    "duration": "2 Days / 1 Night",
                    "price": 3899,
                    "inclusions": "Transport, Hillside Homestay, Expert Mountaineering Guides, Both Fort Treks, All Meals",
                    "type": "Adventure",
                    "highlights": "Padmavati Machi camping, sunset photography, Maratha defense tactics workshop"
                }
            ]
        },
        {
            "name": "Pratapgad Fort",
            "location": "Mahabaleshwar, Satara District",
            "category": "Fort",
            "description": "Built by Moropant Trimbak Pingle under the direction of Shivaji Maharaj in 1656, Pratapgad stands proud amidst dense forests. Famous for the historic clash between Shivaji Maharaj and Afzal Khan, the fort offers double-fortified walls, the Bhavani Mata Temple, and a 17-foot bronze statue of Shivaji Maharaj.",
            "image": "https://images.unsplash.com/photo-1590490360182-c33d57733427?auto=format&fit=crop&w=1200&q=80",
            "estimated_price": 2499,
            "best_time_to_visit": "October to June",
            "highlights": "Bhavani Temple, Afzal Khan Cenotaph, Double Ramparts, Equestrian Statue, Koyna Valley View",
            "duration_hint": "2 Days / 1 Night",
            "featured": 0,
            "packages": [
                {
                    "name": "Pratapgad Battleground Expedition",
                    "duration": "2 Days / 1 Night",
                    "price": 2499,
                    "inclusions": "Hotel stay in Mahabaleshwar outskirts, Guided fort tour, Entry fees, Breakfast & Dinner, Transport from Mahabaleshwar",
                    "type": "Standard",
                    "highlights": "Detailed historic battle reenactment talk, Valley view photography"
                },
                {
                    "name": "Pratapgad & Strawberry Country Tour",
                    "duration": "3 Days / 2 Nights",
                    "price": 5499,
                    "inclusions": "3-Star Mahabaleshwar Resort, Pratapgad Fort Tour, Strawberry Farm Visit, Mapro Garden tour, AC Vehicle",
                    "type": "Deluxe",
                    "highlights": "Fresh strawberry plucking, sunset at Arthur's Seat, boating at Venna Lake"
                }
            ]
        },
        {
            "name": "Lohagad Fort",
            "location": "Lonavala, Pune District",
            "category": "Fort",
            "description": "Lohagad (Iron Fort) rises gracefully above the Sahyadri mountains near Lonavala. Built at 1,033 meters, it is especially famous for the dramatic 'Vinchukata' (scorpion's tail) cliff ridge, ancient water cisterns, and seamless accessibility for trekkers of all ages during the lush monsoon season.",
            "image": "https://images.unsplash.com/photo-1544644181-1484b3fdfc62?auto=format&fit=crop&w=1200&q=80",
            "estimated_price": 1699,
            "best_time_to_visit": "June to February (Monsoon clouds & greenery)",
            "highlights": "Vinchukata Ridge, Ganesh Darwaja, Monsoon Cloud Walking, Bhaja Caves vicinity, Pawna Lake view",
            "duration_hint": "1 Day / Weekend Trek",
            "featured": 0,
            "packages": [
                {
                    "name": "Lohagad & Bhaja Caves Monsoon Trek",
                    "duration": "1 Day",
                    "price": 1699,
                    "inclusions": "Train/Bus transfers from Pune/Mumbai, Certified Trek Leaders, Breakfast & Hot Lunch, Bhaja Caves entry, First aid",
                    "type": "Standard",
                    "highlights": "Walk through roaring waterfalls, 360-degree Pawna dam reservoir views"
                },
                {
                    "name": "Lohagad Trek & Pawna Lake Glamping",
                    "duration": "2 Days / 1 Night",
                    "price": 3799,
                    "inclusions": "Lakeside Camp / Luxury Tent at Pawna Lake, BBQ Dinner, Lohagad Fort Trek, Campfire with Music, Kayaking",
                    "type": "Deluxe",
                    "highlights": "Lakeside star watching, campfire acoustics, morning fog hike"
                }
            ]
        },

        # --- RELIGIOUS PLACES ---
        {
            "name": "Trimbakeshwar Temple",
            "location": "Trimbak, Nashik District",
            "category": "Temple",
            "description": "One of the twelve revered Jyotirlingas of Lord Shiva and the sacred source of the holy Godavari River. Built of classic black basalt stone by Peshwa Balaji Baji Rao, the lingam uniquely embodies Brahma, Vishnu, and Maheshwar crowned with a diamond and emerald studded crown.",
            "image": "https://images.unsplash.com/photo-1609766857041-ed402ea8069a?auto=format&fit=crop&w=1200&q=80",
            "estimated_price": 3999,
            "best_time_to_visit": "September to March",
            "highlights": "Ancient Jyotirlinga, Kushavarta Holy Kund, Brahmagiri Mountain, Peshwa Black Stone Architecture",
            "duration_hint": "2 Days / 1 Night",
            "featured": 1,
            "packages": [
                {
                    "name": "Trimbakeshwar Holy Jyotirlinga Darshan",
                    "duration": "2 Days / 1 Night",
                    "price": 3999,
                    "inclusions": "VIP Darshan Assistance, AC Hotel in Nashik, Brahmagiri foothills visit, Kushavarta holy dip, Dedicated AC Car",
                    "type": "Standard",
                    "highlights": "Special Rudrabhishek pooja arrangement, Panchavati temple tour in Nashik"
                },
                {
                    "name": "Nashik & Trimbakeshwar Divine Yatra",
                    "duration": "3 Days / 2 Nights",
                    "price": 6499,
                    "inclusions": "Premium 4-Star Stay in Nashik, Godavari Maha Aarti, Kalaram Temple, Sula Vineyards evening, All gourmet meals",
                    "type": "Deluxe",
                    "highlights": "Sunset on Ramkund ghats, private priest rituals, temple history guide"
                }
            ]
        },
        {
            "name": "Shirdi Sai Baba Temple",
            "location": "Shirdi, Ahmednagar District",
            "category": "Temple",
            "description": "A world-renowned spiritual pilgrimage site visited by millions of devotees across the globe. Experience the profound peace at the Sai Baba Samadhi Mandir, Dwarkamai mosque where Sai Baba lived, Chavadi, Gurusthan under the neem tree, and the serene Lendi Baug garden.",
            "image": "https://images.unsplash.com/photo-1545232979-fbf67119f8ec?auto=format&fit=crop&w=1200&q=80",
            "estimated_price": 3499,
            "best_time_to_visit": "October to March",
            "highlights": "Sai Baba Samadhi Mandir, Dwarkamai, Chavadi, Gurusthan, Mega Prasadalaya, Shani Shingnapur",
            "duration_hint": "2 Days / 1 Night",
            "featured": 1,
            "packages": [
                {
                    "name": "Shirdi Divine Pilgrimage Package",
                    "duration": "2 Days / 1 Night",
                    "price": 3499,
                    "inclusions": "VIP Samadhi Darshan Pass, 3-Star Hotel Stay near Mandir, AC Coach from Pune/Mumbai, All Vegetarian Meals",
                    "type": "Standard",
                    "highlights": "Kakad Aarti & Dhoop Aarti assistance, Shani Shingnapur excursion included"
                },
                {
                    "name": "Shirdi Spiritual Luxury Retreat",
                    "duration": "3 Days / 2 Nights",
                    "price": 6999,
                    "inclusions": "5-Star Resort Stay, Private Chauffeur AC Sedan, Special VIP Darshan, Shani Shingnapur, Prasad packs delivery",
                    "type": "Deluxe",
                    "highlights": "Personalized pooja thali, devotional music sessions, Sai heritage walk"
                }
            ]
        },
        {
            "name": "Bhimashankar Temple",
            "location": "Khed, Pune District",
            "category": "Temple",
            "description": "Set amidst the dense, biodiverse Sahyadri wildlife sanctuary, Bhimashankar is a prominent Jyotirlinga shrine. Built in the graceful Nagara architectural style with intricate stone carvings, it is also the origin of River Bhima and home to Maharashtra's state animal, the Giant Squirrel (Shekru).",
            "image": "https://images.unsplash.com/photo-1582510003544-4d00b7f74220?auto=format&fit=crop&w=1200&q=80",
            "estimated_price": 3899,
            "best_time_to_visit": "August to February (Post-monsoon & Winter)",
            "highlights": "Ancient Jyotirlinga, Nagara Stone Carvings, Shekru Giant Squirrel Sanctuary, Nagphani Viewpoint",
            "duration_hint": "2 Days / 1 Night",
            "featured": 0,
            "packages": [
                {
                    "name": "Bhimashankar Jyotirlinga & Nature Tour",
                    "duration": "2 Days / 1 Night",
                    "price": 3899,
                    "inclusions": "Forest Eco-resort stay, Special Darshan assistance, Shekru Wildlife Sanctuary walk, AC Vehicle, Sattvik Meals",
                    "type": "Standard",
                    "highlights": "Early morning temple darshan, guided birdwatching & giant squirrel trail"
                },
                {
                    "name": "Sahyadri Sacred Forests & Wildlife Expedition",
                    "duration": "3 Days / 2 Nights",
                    "price": 6200,
                    "inclusions": "Luxury Jungle Cottage, Nagphani Ridge trek, Private Naturalist Guide, All meals, Sunset valley tea session",
                    "type": "Deluxe",
                    "highlights": "Photographic safari for rare Western Ghats flora and endemic orchids"
                }
            ]
        },
        {
            "name": "Grishneshwar Temple",
            "location": "Verul, Chhatrapati Sambhajinagar",
            "category": "Temple",
            "description": "The 12th and final Jyotirlinga mentioned in the Shiva Purana, Grishneshwar was lovingly restored by the noble Queen Ahilyabai Holkar in the 18th century. Constructed with vibrant red and pink stone, it features mesmerizing five-tier shikhara carvings and holy water ponds, right next to the Ellora Caves.",
            "image": "https://images.unsplash.com/photo-1620766182966-c6eb5ed2b788?auto=format&fit=crop&w=1200&q=80",
            "estimated_price": 2999,
            "best_time_to_visit": "October to March",
            "highlights": "12th Sacred Jyotirlinga, Ahilyabai Holkar Architecture, Intricate Red Stone Carvings, Adjacent to Ellora",
            "duration_hint": "2 Days / 1 Night",
            "featured": 0,
            "packages": [
                {
                    "name": "Grishneshwar & Ellora Heritage Combo",
                    "duration": "2 Days / 1 Night",
                    "price": 2999,
                    "inclusions": "VIP Darshan at Grishneshwar, Ellora Caves entry ticket & guide, Hotel in Chhatrapati Sambhajinagar, AC Cab transfers",
                    "type": "Standard",
                    "highlights": "Morning Abhishek at Grishneshwar, afternoon architectural tour of Kailash Temple"
                },
                {
                    "name": "Marathwada Sacred & Historical Circuit",
                    "duration": "3 Days / 2 Nights",
                    "price": 5899,
                    "inclusions": "4-Star Hotel, Grishneshwar Temple, Ellora Caves, Daulatabad Fort, Bibi Ka Maqbara, Chauffeur AC Sedan",
                    "type": "Deluxe",
                    "highlights": "Sound and light show, traditional Marathwada Thali dinner, Himroo shawl shopping"
                }
            ]
        },

        # --- CITIES AND TOURIST PLACES ---
        {
            "name": "Nashik",
            "location": "Nashik District",
            "category": "City",
            "description": "Known as the Wine Capital of India and an ancient city on the banks of Godavari. Nashik seamlessly bridges thousands of years of Ramayana lore at Panchavati and Ramkund with lush contemporary rolling vineyards like Sula and York, offering world-class wine tours and serene river ghats.",
            "image": "https://images.unsplash.com/photo-1510812431401-41d2bd2722f3?auto=format&fit=crop&w=1200&q=80",
            "estimated_price": 4999,
            "best_time_to_visit": "October to March",
            "highlights": "Sula Vineyards & Tasting, Panchavati & Ramkund, Kalaram Temple, Godavari River Ghats, Pandavleni Caves",
            "duration_hint": "3 Days / 2 Nights",
            "featured": 1,
            "packages": [
                {
                    "name": "Nashik Vineyards & Heritage Gateway",
                    "duration": "2 Days / 1 Night",
                    "price": 4999,
                    "inclusions": "Boutique Vineyard Resort Stay, Sula Vineyard Tour & Wine Tasting, Godavari Ghat Heritage Walk, Breakfast",
                    "type": "Deluxe",
                    "highlights": "Grape stomping experience, sunset over Gangapur Dam, curated wine pairing dinner"
                },
                {
                    "name": "Complete Nashik Pilgrimage & Wine Trail",
                    "duration": "3 Days / 2 Nights",
                    "price": 7499,
                    "inclusions": "4-Star Hotel Stay, Trimbakeshwar Jyotirlinga visit, Panchavati temples, Sula & York vineyard tours, Private AC Car",
                    "type": "Premium",
                    "highlights": "Someshwar waterfall visit, Misal Pav food tour, premium reserve wine masterclass"
                }
            ]
        },
        {
            "name": "Pune",
            "location": "Pune District",
            "category": "City",
            "description": "The cultural and intellectual heart of Maharashtra, affectionately called the 'Oxford of the East'. Pune offers a rich tapestry of Peshwa history at Shaniwar Wada, Gandhi's freedom struggle memorabilia at Aga Khan Palace, vibrant FC Road cafes, IT hubs, and scenic hill forts.",
            "image": "https://images.unsplash.com/photo-1596176530529-78163a4f7af2?auto=format&fit=crop&w=1200&q=80",
            "estimated_price": 3999,
            "best_time_to_visit": "July to March",
            "highlights": "Shaniwar Wada Palace, Aga Khan Palace, Sinhagad Fort, Dagdusheth Ganpati Temple, Pune Street Food Walk",
            "duration_hint": "2 Days / 1 Night",
            "featured": 0,
            "packages": [
                {
                    "name": "Pune Cultural & Peshwa Heritage Walk",
                    "duration": "2 Days / 1 Night",
                    "price": 3999,
                    "inclusions": "3-Star Central Pune Hotel, Shaniwar Wada audio tour, Dagdusheth Darshan, Pune Food Trail (Bakharwadi & Puneri Misal), AC Cab",
                    "type": "Standard",
                    "highlights": "Old Pune Peth walk, Raja Dinkar Kelkar Museum, sunset at Vetal Tekdi"
                },
                {
                    "name": "Pune & Lavasa Leisure Break",
                    "duration": "3 Days / 2 Nights",
                    "price": 6799,
                    "inclusions": "4-Star Hotel, Aga Khan Palace, Sinhagad Fort trip, Lavasa lake promenade day trip, Breakfast & Dinners",
                    "type": "Deluxe",
                    "highlights": "Water sports at Lavasa, historic Peshwa history seminar, cultural shopping trail"
                }
            ]
        },
        {
            "name": "Mumbai",
            "location": "Mumbai Metropolitan",
            "category": "City",
            "description": "The legendary City of Dreams and commercial powerhouse of India. Walk the majestic Gateway of India, marvel at Victoria Terminus (CSMT), stroll the Queen's Necklace at Marine Drive, explore Elephanta Caves across Mumbai Harbour, and soak in the vibrant Bollywood and culinary spirit.",
            "image": "https://images.unsplash.com/photo-1570168007204-dfb528c6958f?auto=format&fit=crop&w=1200&q=80",
            "estimated_price": 7999,
            "best_time_to_visit": "November to February",
            "highlights": "Gateway of India, Marine Drive, Chhatrapati Shivaji Maharaj Terminus, Elephanta Caves Ferry, Bandra Sea Link",
            "duration_hint": "3 Days / 2 Nights",
            "featured": 1,
            "packages": [
                {
                    "name": "Mumbai City of Dreams Experience",
                    "duration": "3 Days / 2 Nights",
                    "price": 7999,
                    "inclusions": "3-Star South Mumbai Hotel, AC Sightseeing Cab, Elephanta Caves Ferry & Guide, Marine Drive walk, Breakfast",
                    "type": "Standard",
                    "highlights": "Colaba Causeway shopping, sunset at Girgaon Chowpatty with street food, Bandra Bandstand"
                },
                {
                    "name": "Royal Mumbai Heritage & Bollywood Tour",
                    "duration": "4 Days / 3 Nights",
                    "price": 14999,
                    "inclusions": "Luxury 5-Star Sea-Facing Hotel, Private Chauffeur, Bollywood Film City VIP Tour, Sailing in Mumbai Harbour, All Meals",
                    "type": "Premium",
                    "highlights": "Private sunset yacht charter off Gateway of India, heritage art district walking tour"
                }
            ]
        },
        {
            "name": "Mahabaleshwar",
            "location": "Satara District",
            "category": "Hill Station",
            "description": "The Queen of Hill Stations in the Western Ghats, blessed with misty mountain peaks, evergreen forests, cascading waterfalls, and world-famous strawberry gardens. Highlights include Arthur's Seat, Wilson Point sunrise, boating at Venna Lake, and tasting fresh strawberry cream at Mapro Garden.",
            "image": "/static/images/mahabaleshwar.jpg",
            "estimated_price": 5999,
            "best_time_to_visit": "October to June (Strawberries in Dec-Apr)",
            "highlights": "Arthur's Seat (Queen of Points), Venna Lake Boating, Mapro Garden Strawberries, Elephant's Head Point, Lingmala Waterfall",
            "duration_hint": "3 Days / 2 Nights",
            "featured": 1,
            "packages": [
                {
                    "name": "Mahabaleshwar Strawberry & Valley Retreat",
                    "duration": "3 Days / 2 Nights",
                    "price": 5999,
                    "inclusions": "Hill-view Deluxe Resort Stay, Daily Breakfast & Dinner, Venna Lake Boating voucher, Sightseeing in Private AC Cab",
                    "type": "Deluxe",
                    "highlights": "Strawberry farm walk with complimentary fruit basket, sunset at Kate's Point, Panchgani table land visit"
                },
                {
                    "name": "Mahabaleshwar & Panchgani Honeymoon Special",
                    "duration": "4 Days / 3 Nights",
                    "price": 10999,
                    "inclusions": "Luxury Valley-view Suite with Jacuzzi, Candlelight Dinner, Couple Spa session, Strawberry farm tour, Private Chauffeur Sedan",
                    "type": "Premium",
                    "highlights": "Private picnic basket at Elephant's Head, sunset boat ride, special photography album"
                }
            ]
        },
        {
            "name": "Lonavala",
            "location": "Pune District",
            "category": "Hill Station",
            "description": "Nestled in the lush Sahyadri ranges between Mumbai and Pune, Lonavala is celebrated for its thunderous monsoon waterfalls, misty cliffs, deep green valleys, Tiger's Leap, Bhushi Dam cascades, Karla Buddhist caves, and delicious traditional chikki sweets.",
            "image": "https://images.unsplash.com/photo-1506744038136-46273834b3fb?auto=format&fit=crop&w=1200&q=80",
            "estimated_price": 3699,
            "best_time_to_visit": "June to March (Unmatched monsoon beauty)",
            "highlights": "Tiger's Leap (Vagh Dari), Bhushi Dam, Karla & Bhaja Caves, Duke's Nose, Authentic Maganlal Chikki",
            "duration_hint": "2 Days / 1 Night",
            "featured": 1,
            "packages": [
                {
                    "name": "Lonavala & Khandala Weekend Escape",
                    "duration": "2 Days / 1 Night",
                    "price": 3699,
                    "inclusions": "Lush Hillside Resort with Swimming Pool, Breakfast, Tiger Point & Bhushi Dam tour, Chikki gift pack, AC Transport",
                    "type": "Standard",
                    "highlights": "Monsoon waterfall trekking, photography at Lion's Point, Wax Museum entry"
                },
                {
                    "name": "Pawna & Lonavala Nature Adventure",
                    "duration": "3 Days / 2 Nights",
                    "price": 6499,
                    "inclusions": "1 Night Resort in Lonavala + 1 Night Pawna Lake Glamping, Trek to Lohagad, Kayaking & Bonfire, All Meals",
                    "type": "Deluxe",
                    "highlights": "Lakeside acoustic night, Karla ancient caves exploration, sunset viewpoint coffee"
                }
            ]
        },
        {
            "name": "Alibaug",
            "location": "Raigad Coastal District",
            "category": "Beach",
            "description": "The favorite coastal getaway of Maharashtra, boasting clean golden beaches, sea breeze, coconut groves, and sea forts. Enjoy water sports at Nagaon and Varsoli, walk to Kolaba Fort inside the sea at low tide, and relish mouthwatering fresh Malvani and Konkani seafood.",
            "image": "https://images.unsplash.com/photo-1507525428034-b723cf961d3e?auto=format&fit=crop&w=1200&q=80",
            "estimated_price": 4499,
            "best_time_to_visit": "November to May",
            "highlights": "Kolaba Sea Fort, Nagaon & Varsoli Water Sports, Kashid White Sand Beach, Fresh Konkani Seafood, Speedboat from Gateway",
            "duration_hint": "2 Days / 1 Night",
            "featured": 1,
            "packages": [
                {
                    "name": "Alibaug Beach Break & Water Sports",
                    "duration": "2 Days / 1 Night",
                    "price": 4499,
                    "inclusions": "Beachside Villa/Resort near Nagaon Beach, Speedboat ferry pass from Gateway, Jet Ski & Banana Ride, Breakfast",
                    "type": "Standard",
                    "highlights": "Low-tide horse cart ride to Kolaba Fort, beachside seafood barbecue"
                },
                {
                    "name": "Konkan Coastal Escape (Alibaug & Kashid)",
                    "duration": "3 Days / 2 Nights",
                    "price": 7999,
                    "inclusions": "4-Star Beachfront Luxury Resort, Kashid White Sand excursion, Murud Janjira sea fort boat tour, All Meals",
                    "type": "Deluxe",
                    "highlights": "Private bonfire on the sands, Janjira indestructible marine fort exploration"
                }
            ]
        },
        {
            "name": "Matheran",
            "location": "Raigad District",
            "category": "Hill Station",
            "description": "Asia's only completely automobile-free hill station, preserved in peaceful British-era colonial charm. Surrounded by red laterite forest paths, friendly horses, the historic narrow-gauge toy train, and 38 breathtaking viewpoints overlooking deep forested valleys.",
            "image": "https://images.unsplash.com/photo-1501785888041-af3ef285b470?auto=format&fit=crop&w=1200&q=80",
            "estimated_price": 3899,
            "best_time_to_visit": "October to May",
            "highlights": "Automobile-free Pure Air, Toy Train Ride, Charlotte Lake, Panorama Point (360Â° view), Horseback Trails",
            "duration_hint": "2 Days / 1 Night",
            "featured": 0,
            "packages": [
                {
                    "name": "Matheran Eco-Station Serenity Tour",
                    "duration": "2 Days / 1 Night",
                    "price": 3899,
                    "inclusions": "Heritage Forest Cottage Stay, Aman Lodge toy train tickets / Horse ride assistance, Charlotte Lake walk, All Meals",
                    "type": "Standard",
                    "highlights": "Sunrise at Panorama Point, valley sunset at Louisa Point, pure zero-pollution serenity"
                },
                {
                    "name": "Matheran Colonial Heritage Weekend",
                    "duration": "3 Days / 2 Nights",
                    "price": 6800,
                    "inclusions": "Colonial Heritage British Villa, Private Horseback Riding lessons, Guided Forest Trek, Forest High Tea, All Meals",
                    "type": "Deluxe",
                    "highlights": "St. John's colonial church, valley photography workshop, stargazing session"
                }
            ]
        },
        {
            "name": "Ajanta Caves",
            "location": "Chhatrapati Sambhajinagar District",
            "category": "Caves",
            "description": "A UNESCO World Heritage Masterpiece. Thirty rock-cut Buddhist cave monuments dating from the 2nd century BCE to 480 CE. Nestled in a dramatic horseshoe-shaped gorge of the Waghur River, Ajanta is globally renowned for its miraculous murals, frescoes, and sculpted figures representing Jataka tales.",
            "image": "https://images.unsplash.com/photo-1590050752117-238cb0fb12b1?auto=format&fit=crop&w=1200&q=80",
            "estimated_price": 4999,
            "best_time_to_visit": "October to March",
            "highlights": "UNESCO World Heritage Site, 30 Ancient Buddhist Caves, Jataka Tale Frescoes, Waghur River Gorge Viewpoint, Padmapani Painting",
            "duration_hint": "2 Days / 1 Night",
            "featured": 1,
            "packages": [
                {
                    "name": "Ajanta Caves Ancient Murals Tour",
                    "duration": "2 Days / 1 Night",
                    "price": 4999,
                    "inclusions": "ASI-certified Art Historian Guide, Entry passes & Eco-bus shuttle, 3-Star Hotel in Sambhajinagar, AC Cab transfers, Meals",
                    "type": "Standard",
                    "highlights": "Detailed walk through Cave 1 & 2 masterpieces, panoramic gorge viewpoint photo stop"
                },
                {
                    "name": "Ajanta & Ellora Twin UNESCO World Heritage Expedition",
                    "duration": "4 Days / 3 Nights",
                    "price": 9999,
                    "inclusions": "4-Star Hotel, Both Ajanta & Ellora caves comprehensive tours, Daulatabad Fort, Bibi Ka Maqbara, Chauffeur AC Sedan",
                    "type": "Deluxe",
                    "highlights": "Archaeological lecture by senior historian, traditional Paithani weaving center visit"
                }
            ]
        },
        {
            "name": "Ellora Caves",
            "location": "Chhatrapati Sambhajinagar District",
            "category": "Caves",
            "description": "One of the world's greatest architectural wonders and a UNESCO World Heritage site. Featuring 34 rock-cut temples representing Buddhism, Hinduism, and Jainism harmony. Its crown jewel, the Kailash Temple (Cave 16), is the world's largest monolithic rock excavation, carved top-to-bottom from a single cliff.",
            "image": "/static/images/ellora caves.jpg",
            "estimated_price": 4699,
            "best_time_to_visit": "October to March",
            "highlights": "Kailash Temple (Monolithic Wonder), 34 Rock-Cut Caves, Jain Indra Sabha, Buddhist Carpenter's Cave, Dashavatara Cave",
            "duration_hint": "2 Days / 1 Night",
            "featured": 1,
            "packages": [
                {
                    "name": "Ellora & Kailash Temple Monolithic Marvel",
                    "duration": "2 Days / 1 Night",
                    "price": 4699,
                    "inclusions": "VIP Entrance passes, Specialized ASI Architectural Guide, 3-Star Hotel Stay, Grishneshwar Jyotirlinga visit, AC Cab",
                    "type": "Standard",
                    "highlights": "In-depth engineering breakdown of Cave 16 Kailash Temple, Jain rock sculptures"
                },
                {
                    "name": "Grand Marathwada Heritage Tour",
                    "duration": "3 Days / 2 Nights",
                    "price": 7999,
                    "inclusions": "4-Star Heritage Hotel, Ellora Caves, Daulatabad Fort secret passages tour, Bibi Ka Maqbara, All Meals & AC Transport",
                    "type": "Deluxe",
                    "highlights": "Sunset from Daulatabad Fort citadel, authentic Mughlai & Maharashtrian cuisine"
                }
            ]
        }
    ]

    for d in destinations_data:
        cursor.execute("""
            INSERT INTO destinations (name, location, category, description, image, estimated_price, best_time_to_visit, highlights, duration_hint, featured)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            d["name"], d["location"], d["category"], d["description"],
            d["image"], d["estimated_price"], d["best_time_to_visit"],
            d["highlights"], d["duration_hint"], d["featured"]
        ))
        dest_id = cursor.lastrowid

        for pkg in d["packages"]:
            cursor.execute("""
                INSERT INTO packages (destination_id, package_name, duration, price, inclusions, package_type, highlights)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                dest_id, pkg["name"], pkg["duration"], pkg["price"],
                pkg["inclusions"], pkg.get("type", "Standard"), pkg.get("highlights", "")
            ))

def seed_sample_bookings(cursor):
    """Seed initial sample bookings for realistic admin stats."""
    sample_bookings = [
        ("MT-2026-A1092", 2, 1, 1, "2026-12-15", 2, 6998, "Rajesh Patil", "customer@example.com", "+91 91234 56789", "Need vegetarian meals during trek", "Confirmed"),
        ("MT-2026-B8841", 3, 7, 13, "2026-12-24", 4, 13996, "Sneha Deshmukh", "sneha.deshmukh@example.com", "+91 99887 76655", "Senior citizen traveling, require ground floor room", "Pending"),
        ("MT-2026-C4472", 2, 13, 23, "2026-11-28", 2, 11998, "Rajesh Patil", "customer@example.com", "+91 91234 56789", "Anniversary trip, flower decoration in room please", "Confirmed"),
        ("MT-2026-D9012", 3, 17, 31, "2027-01-05", 2, 9998, "Sneha Deshmukh", "sneha.deshmukh@example.com", "+91 99887 76655", "Need English-speaking ASI historian guide", "Completed")
    ]

    for b in sample_bookings:
        cursor.execute("""
            INSERT INTO bookings (booking_reference, user_id, destination_id, package_id, travel_date, number_of_travellers, total_amount, contact_name, contact_email, contact_phone, special_requests, booking_status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, b)

def seed_testimonials(cursor):
    """Seed customer testimonials from Maharashtra travelers."""
    testimonials = [
        ("Aniket Kulkarni", "Pune", "Our family trip to Raigad Fort with MahaTravel was unforgettable. The local historian brought Maratha history alive, and the Maharashtrian meals were out of this world!", 5, "https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?auto=format&fit=crop&w=200&q=80"),
        ("Pooja Shah", "Mumbai", "The Shirdi VIP Darshan package saved us hours of waiting in line. The hotel was immaculate, and the private cab driver was courteous and punctual. Highly recommend MahaTravel!", 5, "https://images.unsplash.com/photo-1494790108377-be9c29b29330?auto=format&fit=crop&w=200&q=80"),
        ("Vikramaditya Shinde", "Nagpur", "Visiting Ellora and Kailash Temple was a bucket-list dream. MahaTravel's ASI certified guide made every stone relief come to life. Smooth booking and top-notch customer support.", 5, "https://images.unsplash.com/photo-1500648767791-00dcc994a43e?auto=format&fit=crop&w=200&q=80"),
        ("Gauri Joshi", "Thane", "We booked the Mahabaleshwar Strawberry Retreat for our anniversary. Stunning valley views, fresh strawberry farm picking, and romantic candlelit dinners. 10/10 service!", 5, "https://images.unsplash.com/photo-1534528741775-53994a69daeb?auto=format&fit=crop&w=200&q=80")
    ]

    for t in testimonials:
        cursor.execute("""
            INSERT INTO testimonials (name, location, comment, rating, avatar)
            VALUES (?, ?, ?, ?, ?)
        """, t)
