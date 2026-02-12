import os
import requests
from dotenv import load_dotenv
import base64

load_dotenv()

class ExotelService:
    def __init__(self):
        self.account_sid = os.getenv('EXOTEL_ACCOUNT_SID')
        self.api_key = os.getenv('EXOTEL_API_KEY')
        self.api_token = os.getenv('EXOTEL_API_TOKEN')
        self.exotel_number = os.getenv('EXOTEL_PHONE_NUMBER')
        self.doctor_number = os.getenv('EXOTEL_DOCTOR_NUMBER')
        
        # Base64 encode API credentials
        credentials = f"{self.api_key}:{self.api_token}"
        self.encoded_credentials = base64.b64encode(credentials.encode()).decode()
        
        self.base_url = f"https://api.exotel.com/v1/Accounts/{self.account_sid}"
        
    def make_emergency_call(self, patient_number, doctor_name="Dr. Sovyam"):
        """
        Make emergency call from patient to doctor via Exotel
        """
        try:
            headers = {
                'Authorization': f'Basic {self.encoded_credentials}',
                'Content-Type': 'application/json'
            }
            
            # Exotel API payload
            payload = {
                'From': patient_number,  # Patient's number (can be dummy for demo)
                'To': self.doctor_number,  # Your number
                'CallerId': self.exotel_number,  # Your Exotel virtual number
                'CallType': 'trans',  # Two-way call
                'StatusCallback': 'http://your-server.com/call-status',  # Optional: For call status updates
                'TimeLimit': '300',  # 5 minutes max
                'Record': 'true',  # Record call for medical records
                'CustomField': {
                    'emergency_type': 'railway_medical',
                    'doctor_name': doctor_name,
                    'system': 'AarogyaFlow'
                }
            }
            
            print(f"📞 Making Exotel call to {self.doctor_number}...")
            
            response = requests.post(
                f"{self.base_url}/Calls/connect.json",
                headers=headers,
                json=payload,
                timeout=10
            )
            
            if response.status_code == 200:
                call_data = response.json()
                print(f"✅ Exotel call initiated: {call_data.get('Call', {}).get('Sid')}")
                return {
                    'success': True,
                    'call_sid': call_data.get('Call', {}).get('Sid'),
                    'status': 'initiated',
                    'doctor_number': self.doctor_number,
                    'exotel_number': self.exotel_number,
                    'message': f'Call connecting to {doctor_name}'
                }
            else:
                print(f"❌ Exotel API error: {response.status_code} - {response.text}")
                return {
                    'success': False,
                    'error': f'Exotel API error: {response.status_code}'
                }
                
        except Exception as e:
            print(f"❌ Exotel call failed: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def send_emergency_sms(self, to_number, message, doctor_name="Dr. Sovyam"):
        """
        Send emergency SMS via Exotel
        """
        try:
            headers = {
                'Authorization': f'Basic {self.encoded_credentials}',
                'Content-Type': 'application/json'
            }
            
            payload = {
                'From': self.exotel_number,
                'To': to_number,
                'Body': message,
                'Priority': 'high',
                'Type': 'transactional'
            }
            
            response = requests.post(
                f"{self.base_url}/Sms/send.json",
                headers=headers,
                json=payload,
                timeout=10
            )
            
            if response.status_code == 200:
                return {
                    'success': True,
                    'sms_id': response.json().get('Sms', {}).get('Sid'),
                    'status': 'sent'
                }
            else:
                return {
                    'success': False,
                    'error': f'SMS send failed: {response.status_code}'
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_call_status(self, call_sid):
        """
        Get status of a call
        """
        try:
            headers = {
                'Authorization': f'Basic {self.encoded_credentials}',
                'Content-Type': 'application/json'
            }
            
            response = requests.get(
                f"{self.base_url}/Calls/{call_sid}.json",
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                return None
                
        except Exception as e:
            print(f"Error getting call status: {e}")
            return None
    
    def initiate_doctor_conference(self, patient_context, doctor_numbers=None):
        """
        Initiate conference call between patient and multiple doctors
        """
        try:
            headers = {
                'Authorization': f'Basic {self.encoded_credentials}',
                'Content-Type': 'application/json'
            }
            
            # Default to your number if no doctor numbers provided
            if not doctor_numbers:
                doctor_numbers = [self.doctor_number]
            
            # Create flow for conference call
            flow = {
                'name': f'Emergency_Conference_{patient_context.get("emergency_id")}',
                'steps': [
                    {
                        'action': 'conference',
                        'name': 'Medical Emergency Conference',
                        'music': 'wait',
                        'maxDuration': '600',  # 10 minutes
                        'record': 'true',
                        'participants': [
                            {
                                'number': self.doctor_number,
                                'name': 'Dr. Sovyam',
                                'role': 'moderator'
                            }
                        ]
                    }
                ]
            }
            
            payload = {
                'flow': flow,
                'from': self.exotel_number,
                'to': doctor_numbers[0],  # First doctor
                'status_callback': 'http://your-server.com/conference-status'
            }
            
            response = requests.post(
                f"{self.base_url}/Flows/start.json",
                headers=headers,
                json=payload,
                timeout=10
            )
            
            if response.status_code == 200:
                return {
                    'success': True,
                    'conference_id': response.json().get('Conference', {}).get('Sid'),
                    'message': 'Emergency conference call initiated'
                }
            else:
                return {
                    'success': False,
                    'error': response.text
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }


# Singleton instance
exotel_service = ExotelService()