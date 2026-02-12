import uuid
from datetime import datetime
import mysql.connector
from mysql.connector import Error

class EmergencyManager:
    """Handles Steps 1-3: Trigger → Context → Session"""
    
    @staticmethod
    def get_db_connection():
        """Get database connection"""
        return mysql.connector.connect(
            host='localhost',
            user='root',
            password='',  # Change if you have password
            database='aarogyaflow'
        )
    
    @staticmethod
    def trigger_emergency(user_id, data):
        """Step 1: Emergency Triggered"""
        emergency_id = f"EMG-{uuid.uuid4().hex[:8].upper()}"
        
        # Step 2: Capture Context
        context = EmergencyManager._capture_context(emergency_id, data)
        
        # Step 3: Create Emergency Session
        try:
            conn = EmergencyManager.get_db_connection()
            cursor = conn.cursor()
            
            query = """
            INSERT INTO aarogyaflow.emergencies 
            (id, triggered_by, train_number, coach_number, seat_number, 
             symptoms, emergency_type, next_station, eta_minutes, status, timestamp)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, NOW())
            """
            
            cursor.execute(query, (
                emergency_id,
                user_id,
                context['train_number'],
                context['coach_number'],
                context['seat_number'],
                context['symptoms'],
                context['emergency_type'],
                context['next_station'],
                context['eta_minutes'],
                'triggered'
            ))
            
            conn.commit()
            cursor.close()
            conn.close()
            
            print(f"✅ Emergency created: {emergency_id}")
            
            return {
                'emergency_id': emergency_id,
                'context': context,
                'message': 'Emergency registered. Searching for help...'
            }
            
        except Error as e:
            print(f"❌ Database error: {e}")
            return {'error': 'Database error', 'details': str(e)}
    
    @staticmethod
    def _capture_context(emergency_id, data):
        """Step 2: Context Capture"""
        # Mock train data
        train_info = {
            '12952': {'name': 'Rajdhani', 'next_station': 'Nagpur', 'eta': 32, 'platform': '3'},
            '12302': {'name': 'Duronto', 'next_station': 'Surat', 'eta': 45, 'platform': '1'}
        }
        
        train_num = data.get('train_number', '12952')
        info = train_info.get(train_num, train_info['12952'])
        
        # FIXED: Added all required fields
        return {
            'emergency_id': emergency_id,
            'train_number': train_num,
            'train_name': info['name'],
            'next_station': info['next_station'],
            'eta_minutes': info['eta'],
            'platform_number': info['platform'],
            'coach_number': data.get('coach_number', 'B3'),
            'seat_number': data.get('seat_number', '45'),
            'symptoms': data.get('symptoms', ''),
            'emergency_type': 'pending_doctor'
        }
    
    @staticmethod
    def get_emergency(emergency_id):
        """Get emergency details"""
        try:
            conn = EmergencyManager.get_db_connection()
            cursor = conn.cursor(dictionary=True)
            
            query = "SELECT * FROM aarogyaflow.emergencies WHERE id = %s"
            cursor.execute(query, (emergency_id,))
            result = cursor.fetchone()
            
            cursor.close()
            conn.close()
            
            return result
        except Error as e:
            print(f"Database error: {e}")
            return None
    
    @staticmethod
    def update_status(emergency_id, status, doctor_id=None):
        """Update emergency status"""
        try:
            conn = EmergencyManager.get_db_connection()
            cursor = conn.cursor()
            
            if doctor_id:
                query = """
                UPDATE aarogyaflow.emergencies 
                SET status = %s, current_doctor_id = %s 
                WHERE id = %s
                """
                cursor.execute(query, (status, doctor_id, emergency_id))
            else:
                query = "UPDATE aarogyaflow.emergencies SET status = %s WHERE id = %s"
                cursor.execute(query, (status, emergency_id))
            
            conn.commit()
            cursor.close()
            conn.close()
            return True
        except Error as e:
            print(f"Update error: {e}")
            return False