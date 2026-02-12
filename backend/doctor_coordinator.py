import random
import mysql.connector
from mysql.connector import Error

class DoctorCoordinator:
    """Handles Steps 4-6: Doctor Discovery → Alert → Connection"""
    
    @staticmethod
    def get_db_connection():
        """Get database connection"""
        return mysql.connector.connect(
            host='localhost',
            user='root',
            password='',
            database='aarogyaflow'
        )
    
    @staticmethod
    def find_onboard_doctors(train_number, coach=None):
        """Step 4: On-Train Doctor Discovery"""
        try:
            conn = DoctorCoordinator.get_db_connection()
            cursor = conn.cursor(dictionary=True)
            
            # Find doctors on same train
            query = """
            SELECT * FROM aarogyaflow.passengers 
            WHERE train_number = %s AND is_doctor = TRUE AND is_available = TRUE
            """
            cursor.execute(query, (train_number,))
            doctors = cursor.fetchall()
            
            # Find medical personnel
            query = """
            SELECT * FROM aarogyaflow.passengers 
            WHERE train_number = %s AND is_medical_personnel = TRUE AND is_available = TRUE
            """
            cursor.execute(query, (train_number,))
            medical = cursor.fetchall()
            
            cursor.close()
            conn.close()
            
            results = []
            
            for doc in doctors:
                distance = DoctorCoordinator._coach_distance(doc['coach_number'], coach) if coach else 0
                results.append({
                    'id': doc['id'], 'name': doc['name'], 'type': 'doctor',
                    'specialty': doc['doctor_specialty'], 'coach': doc['coach_number'],
                    'seat': doc['seat_number'], 'phone': doc['phone'], 'distance': distance
                })
            
            for medic in medical:
                distance = DoctorCoordinator._coach_distance(medic['coach_number'], coach) if coach else 0
                results.append({
                    'id': medic['id'], 'name': medic['name'], 'type': 'medical',
                    'coach': medic['coach_number'], 'seat': medic['seat_number'],
                    'phone': medic['phone'], 'distance': distance
                })
            
            # Sort by proximity
            if coach:
                results.sort(key=lambda x: x['distance'])
            
            return results[:3]  # Top 3 closest
            
        except Error as e:
            print(f"Database error: {e}")
            return []
    
    @staticmethod
    def _coach_distance(coach1, coach2):
        """Calculate distance between coaches"""
        if not coach1 or not coach2:
            return 0
        try:
            # Simple: A1 vs B3 = distance 2
            c1_num = int(''.join(filter(str.isdigit, coach1)))
            c2_num = int(''.join(filter(str.isdigit, coach2)))
            return abs(c1_num - c2_num)
        except:
            return 10
    
    @staticmethod
    def alert_doctor(doctor, emergency_context):
        """Step 5: Alert Doctor"""
        # In hackathon, we simulate alerts
        print(f"🚨 Alerting {doctor['name']} (Coach {doctor['coach']})")
        print(f"   Emergency: Coach {emergency_context['coach_number']}, Seat {emergency_context['seat_number']}")
        print(f"   Symptoms: {emergency_context['symptoms'][:50]}...")
        
        return {
            'doctor_id': doctor['id'],
            'doctor_name': doctor['name'],
            'alert_sent': True,
            'methods': ['in_app', 'vibration', 'notification'],
            'message': f"Dr. {doctor['name']} alerted about emergency"
        }
    
    @staticmethod
    def establish_connection(emergency_id, doctor_id, network_quality='good'):
        """Step 6: Establish Adaptive Connection"""
        # Determine connection type based on network
        if network_quality == 'good':
            connection_type = 'webrtc_video'
        elif network_quality == 'fair':
            connection_type = 'webrtc_audio'
        else:
            connection_type = 'websocket_text'
        
        return {
            'emergency_id': emergency_id,
            'doctor_id': doctor_id,
            'connection_type': connection_type,
            'room_id': f"room_{emergency_id}",
            'status': 'connected',
            'message': f'Established {connection_type} connection'
        }
    
    @staticmethod
    def check_doctor_response(doctor_id, emergency_id):
        """Simulate doctor response"""
        # 80% chance doctor accepts
        return random.random() > 0.2