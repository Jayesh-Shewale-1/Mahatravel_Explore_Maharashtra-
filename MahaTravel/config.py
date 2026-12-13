import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'mahatravel-secret-key-explore-maharashtra-2026')
    DATABASE = os.path.join(BASE_DIR, 'database', 'maharashtra_travel.db')
    DEBUG = True
    ADMIN_EMAIL = 'admin@mahatravel.com'
    ADMIN_DEFAULT_PASSWORD = 'Admin@123'

    # Supabase Backend Configuration
    SUPABASE_URL = os.environ.get('SUPABASE_URL', 'https://pgynfymixezvtzdnszru.supabase.co')
    SUPABASE_ANON_KEY = os.environ.get(
        'SUPABASE_ANON_KEY',
        'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InBneW5meW1peGV6dnR6ZG5zenJ1Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3OTQ4MTQ0ODksImV4cCI6MjExMDM5MDQ4OX0.kLbmhG2FIf3L0WECza4EZBU8Og2Hkh0iwgMXUvSaLaY'
    )
    SUPABASE_ENABLED = True
