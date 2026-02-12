import requests
import random
from datetime import datetime, timedelta

class RailwayAPI:
    """Real/Simulated Railway Data"""
    
    @staticmethod
    def get_live_train_status_mobile(train_number):
        """RailYatri Mobile API (more likely to work)"""
        url = "https://railyatri.in/api/v3/train_running_status"
        
        headers = {
            'User-Agent': 'RailYatri/4.4.1 (Android)',
            'Content-Type': 'application/json',
            'Authorization': 'Bearer public_mobile_key'  # They use public tokens
        }
        
        payload = {
            "train_number": train_number,
            "date": datetime.now().strftime("%Y-%m-%d")
        }
        
        try:
            response = requests.post(url, json=payload, headers=headers, timeout=5)
            if response.status_code == 200:
                return response.json()
        except:
            pass
        
        return None
    
    @staticmethod
    def _create_smart_mock_data(train_number):
        """Smart mock data with realistic timing"""
        trains = {
            '12952': {
                'name': 'Rajdhani Express',
                'route': ['NDLS', 'GWL', 'JHS', 'BPL', 'NGP', 'MMR'],
                'speed_range': (80, 110),  # km/h
                'station_distances': {'NDLS-GWL': 200, 'GWL-JHS': 180, 'JHS-BPL': 220, 'BPL-NGP': 150}
            }
        }
        
        train_info = trains.get(train_number, trains['12952'])
        
        # Calculate realistic position
        current_time = datetime.now().hour
        if 8 <= current_time <= 12:
            position = 'Between GWL and JHS'
            next_station = 'JHS'
            distance_km = 120
        elif 12 < current_time <= 16:
            position = 'Between JHS and BPL'
            next_station = 'BPL'
            distance_km = 150
        else:
            position = 'Between BPL and NGP'
            next_station = 'NGP'
            distance_km = 100
        
        # Calculate ETA based on speed and distance
        avg_speed = random.randint(*train_info['speed_range'])
        eta_minutes = int((distance_km / avg_speed) * 60)
        
        # Add random delay (0-30 minutes)
        delay = random.randint(0, 30)
        eta_minutes += delay
        
        return {
            'train_number': train_number,
            'train_name': train_info['name'],
            'current_position': position,
            'next_station': next_station,
            'next_station_full': RailwayAPI._get_station_name(next_station),
            'distance_km': distance_km,
            'speed_kph': avg_speed,
            'delay_minutes': delay,
            'eta_minutes': eta_minutes,
            'estimated_arrival': (datetime.now() + timedelta(minutes=eta_minutes)).strftime('%H:%M'),
            'platform': random.choice(['1', '2', '3']),
            'data_source': 'simulated_real_time'
        }
    
    @staticmethod
    def _get_station_name(code):
        """Station code to full name"""
        stations = {
            'NDLS': 'New Delhi',
            'GWL': 'Gwalior',
            'JHS': 'Jhansi Junction',
            'BPL': 'Bhopal',
            'NGP': 'Nagpur',
            'MMR': 'Mumbai'
        }
        return stations.get(code, code)
    
    @staticmethod
    def calculate_medical_team_timing(train_eta, station):
        """Medical team ko kitna time milega"""
        station_prep_times = {
            'Nagpur': 8,    # Big station, medical facility available
            'Bhopal': 10,   # Big station
            'Jhansi': 12,   # Medium station
            'Gwalior': 15   # Smaller station
        }
        
        prep_time = station_prep_times.get(station, 10)
        
        # Delivery partner timing calculation
        # Assume delivery partner is 5km from station
        delivery_partner_time = random.randint(10, 25)  # 10-25 minutes
        
        return {
            'medical_team_prep_time': prep_time,
            'delivery_partner_eta': delivery_partner_time,
            'can_medical_team_make_it': train_eta > prep_time,
            'can_delivery_make_it': train_eta > delivery_partner_time,
            'suggested_action': 'Medical team will be ready' if train_eta > prep_time else 'Use delivery partner'
        }