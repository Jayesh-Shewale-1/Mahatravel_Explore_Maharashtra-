"""
Supabase Client Module for MahaTravel
Handles real-time synchronization of inquiries, bookings, and customer registrations
with the Supabase Postgres Backend.
"""

import logging
import requests
from config import Config

logger = logging.getLogger(__name__)

class SupabaseClient:
    def __init__(self):
        self.url = Config.SUPABASE_URL.rstrip('/')
        self.key = Config.SUPABASE_ANON_KEY
        self.enabled = Config.SUPABASE_ENABLED
        self.timeout = 5  # 5 seconds timeout to keep web requests snappy

    def _get_headers(self):
        return {
            'apikey': self.key,
            'Authorization': f'Bearer {self.key}',
            'Content-Type': 'application/json',
            'Prefer': 'return=representation'
        }

    def save_contact_inquiry(self, name, email, phone, subject, message):
        """Save a new contact inquiry to Supabase contact_messages table."""
        if not self.enabled or not self.url:
            return None

        endpoint = f"{self.url}/rest/v1/contact_messages"
        payload = {
            'name': name,
            'email': email,
            'phone': phone or '',
            'subject': subject,
            'message': message
        }

        try:
            response = requests.post(
                endpoint,
                json=payload,
                headers=self._get_headers(),
                timeout=self.timeout
            )
            if response.status_code in (200, 201):
                logger.info("Successfully synced contact inquiry to Supabase.")
                return response.json()
            else:
                logger.warning(f"Supabase returned status {response.status_code}: {response.text}")
                return None
        except Exception as e:
            logger.error(f"Error syncing contact inquiry to Supabase: {e}")
            return None

    def save_booking(self, booking_data):
        """Save a new trip booking reservation to Supabase bookings table."""
        if not self.enabled or not self.url:
            return None

        endpoint = f"{self.url}/rest/v1/bookings"
        payload = {
            'booking_reference': booking_data.get('booking_reference'),
            'destination_id': booking_data.get('destination_id'),
            'destination_name': booking_data.get('destination_name'),
            'package_id': booking_data.get('package_id'),
            'package_name': booking_data.get('package_name'),
            'travel_date': str(booking_data.get('travel_date')),
            'number_of_travellers': int(booking_data.get('number_of_travellers', 1)),
            'total_amount': float(booking_data.get('total_amount', 0)),
            'contact_name': booking_data.get('contact_name'),
            'contact_email': booking_data.get('contact_email'),
            'contact_phone': booking_data.get('contact_phone'),
            'special_requests': booking_data.get('special_requests', ''),
            'booking_status': booking_data.get('booking_status', 'Pending')
        }

        try:
            response = requests.post(
                endpoint,
                json=payload,
                headers=self._get_headers(),
                timeout=self.timeout
            )
            if response.status_code in (200, 201):
                logger.info(f"Successfully synced booking {booking_data.get('booking_reference')} to Supabase.")
                return response.json()
            else:
                logger.warning(f"Supabase booking sync returned {response.status_code}: {response.text}")
                return None
        except Exception as e:
            logger.error(f"Error syncing booking to Supabase: {e}")
            return None

    def save_user(self, user_data):
        """Sync a registered user to Supabase users table."""
        if not self.enabled or not self.url:
            return None

        endpoint = f"{self.url}/rest/v1/users"
        payload = {
            'name': user_data.get('name'),
            'email': user_data.get('email'),
            'phone': user_data.get('phone', ''),
            'password_hash': user_data.get('password_hash'),
            'role': user_data.get('role', 'customer')
        }

        try:
            response = requests.post(
                endpoint,
                json=payload,
                headers=self._get_headers(),
                timeout=self.timeout
            )
            if response.status_code in (200, 201):
                logger.info(f"Successfully synced user {user_data.get('email')} to Supabase.")
                return response.json()
            else:
                logger.warning(f"Supabase user sync returned {response.status_code}: {response.text}")
                return None
        except Exception as e:
            logger.error(f"Error syncing user to Supabase: {e}")
            return None

    def update_booking_status(self, booking_ref, new_status):
        """Update booking status in Supabase."""
        if not self.enabled or not self.url:
            return None

        endpoint = f"{self.url}/rest/v1/bookings?booking_reference=eq.{booking_ref}"
        payload = {'booking_status': new_status}

        try:
            response = requests.patch(
                endpoint,
                json=payload,
                headers=self._get_headers(),
                timeout=self.timeout
            )
            return response.status_code in (200, 204)
        except Exception as e:
            logger.error(f"Error updating booking status in Supabase: {e}")
            return False

# Global instance for easy import
supabase_client = SupabaseClient()
