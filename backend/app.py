import os
from dotenv import load_dotenv
from flask import Flask, request, jsonify
from flask_socketio import SocketIO, emit, join_room
from flask_cors import CORS
import mysql.connector
from mysql.connector import Error
from exotel_service import exotel_service

# Load env
load_dotenv()

# Create app
app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'your-secret-key-here')

# Initialize
CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*")

# Import modules (NO SQLAlchemy)
from emergency_manager import EmergencyManager
from doctor_coordinator import DoctorCoordinator
from railway_dispatcher import RailwayDispatcher

# Function to add sample data to your MySQL database
def add_sample_data():
    """Add sample doctors and passengers to your MySQL database"""
    try:
        conn = mysql.connector.connect(
            host='localhost',
            user='root',
            password='',
            database='aarogyaflow'
        )
        cursor = conn.cursor()
        
        # Clear existing sample data
        cursor.execute("DELETE FROM aarogyaflow.passengers WHERE ticket_number LIKE 'DR%' OR ticket_number LIKE 'PA%'")
        
        # Add sample doctors
        doctors = [
            ("DR001", "Dr. Sharma", "+919876543210", "12952", "A1", "12", True, "Cardiology", True, True),
            ("DR002", "Dr. Patel", "+919876543211", "12952", "B2", "25", True, "General", True, True),
            ("NUR001", "Nurse Arjun", "+919876543212", "12952", "S3", "42", False, None, True, True),
            ("PA001", "Ravi Verma", "+919876543213", "12952", "B3", "45", False, None, False, True),
            ("PA002", "Sunita Reddy", "+919876543214", "12952", "A2", "18", False, None, False, True)
        ]
        
        query = """
        INSERT INTO aarogyaflow.passengers 
        (ticket_number, name, phone, train_number, coach_number, seat_number, 
         is_doctor, doctor_specialty, is_medical_personnel, is_available)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        
        for doctor in doctors:
            cursor.execute(query, doctor)
        
        conn.commit()
        cursor.close()
        conn.close()
        
        print("✅ Sample data added to MySQL: 2 doctors, 1 nurse, 2 passengers")
        
    except Error as e:
        print(f"⚠️ Error adding sample data: {e}")

# Add sample data when app starts
print("🚀 AarogyaFlow Emergency System Starting...")
add_sample_data()
print("📡 WebSocket: ws://localhost:5000")
print("🌐 REST API: http://localhost:5000")
print("📞 Exotel Telecom: ACTIVE - Your phone will ring on emergency!")

# ==================== EXOTEL API ENDPOINTS ====================

@app.route('/api/exotel/call', methods=['POST'])
def initiate_exotel_call():
    """Initiate Exotel emergency call"""
    data = request.json
    
    # Make the call
    result = exotel_service.make_emergency_call(
        patient_number=data.get('patient_number', '+911234567890'),
        doctor_name=data.get('doctor_name', 'Dr. Sovyam')
    )
    
    return jsonify(result)

@app.route('/api/exotel/sms', methods=['POST'])
def send_exotel_sms():
    """Send emergency SMS via Exotel"""
    data = request.json
    
    result = exotel_service.send_emergency_sms(
        to_number=data.get('to'),
        message=data.get('message'),
        doctor_name=data.get('doctor_name', 'Dr. Sovyam')
    )
    
    return jsonify(result)

@app.route('/api/exotel/call-status/<call_sid>', methods=['GET'])
def get_exotel_call_status(call_sid):
    """Get status of an Exotel call"""
    status = exotel_service.get_call_status(call_sid)
    
    if status:
        return jsonify(status)
    else:
        return jsonify({'error': 'Call not found'}), 404

@app.route('/exotel/callback', methods=['POST'])
def exotel_callback():
    """Webhook for Exotel call status updates"""
    data = request.form
    
    call_sid = data.get('CallSid')
    call_status = data.get('CallStatus')
    from_number = data.get('From')
    to_number = data.get('To')
    duration = data.get('DialCallDuration', '0')
    
    print(f"📞 EXOTEL CALLBACK RECEIVED:")
    print(f"   Call SID: {call_sid}")
    print(f"   Status: {call_status}")
    print(f"   From: {from_number}")
    print(f"   To: {to_number}")
    print(f"   Duration: {duration} seconds")
    
    # Emit to frontend via WebSocket
    socketio.emit('exotel_call_update', {
        'call_sid': call_sid,
        'status': call_status,
        'duration': duration,
        'timestamp': datetime.utcnow().isoformat()
    })
    
    return 'OK', 200

# ==================== REST API ====================

@app.route('/')
def home():
    return jsonify({
        'service': 'AarogyaFlow Emergency System',
        'status': 'running',
        'database': 'MySQL (Direct Connection)',
        'telecom': 'Exotel Enterprise Voice',
        'exotel_status': 'ACTIVE - Ready to call',
        'message': 'Emergency calls will ring on +918093644331',
        'endpoints': {
            '/api/trigger': 'POST - Trigger emergency',
            '/api/emergency/<id>': 'GET - Get emergency status',
            '/api/doctors/<train>': 'GET - Find doctors on train',
            '/api/exotel/call': 'POST - Initiate Exotel call',
            '/api/exotel/sms': 'POST - Send Exotel SMS',
            '/api/test': 'GET - Test endpoint'
        }
    })

@app.route('/api/test', methods=['GET'])
def test():
    return jsonify({
        'status': 'ok', 
        'message': 'AarogyaFlow backend is running',
        'exotel': {
            'configured': bool(os.getenv('EXOTEL_ACCOUNT_SID')),
            'virtual_number': os.getenv('EXOTEL_EXOPHONE', 'Not configured'),
            'doctor_number': os.getenv('YOUR_PERSONAL_NUMBER', '+918093644331')
        }
    })

@app.route('/api/trigger', methods=['POST'])
def trigger_emergency():
    """Step 1-3: Trigger emergency"""
    data = request.json
    user_id = data.get('user_id', 4)  # Default to Ravi Verma's ID
    
    result = EmergencyManager.trigger_emergency(user_id, data)
    
    if 'error' in result:
        return jsonify(result), 500
    
    # Step 4: Find doctors
    doctors = DoctorCoordinator.find_onboard_doctors(
        result['context']['train_number'],
        result['context']['coach_number']
    )
    
    response = {
        **result,
        'doctors_found': len(doctors) > 0,
        'doctors': doctors[:2] if doctors else [],
        'exotel_ready': True,
        'emergency_contact': os.getenv('YOUR_PERSONAL_NUMBER', '+918093644331')
    }
    
    return jsonify(response)

@app.route('/api/emergency/<emergency_id>', methods=['GET'])
def get_emergency(emergency_id):
    """Get emergency status"""
    emergency = EmergencyManager.get_emergency(emergency_id)
    if emergency:
        return jsonify(emergency)
    return jsonify({'error': 'Emergency not found'}), 404

@app.route('/api/doctors/<train_number>', methods=['GET'])
def get_doctors(train_number):
    """Find doctors on a train"""
    doctors = DoctorCoordinator.find_onboard_doctors(train_number)
    return jsonify({
        'train_number': train_number,
        'doctors_found': len(doctors),
        'doctors': doctors
    })

# ==================== WEB SOCKET ====================

active_emergencies = {}

@socketio.on('connect')
def handle_connect():
    print(f"📡 Client connected: {request.sid}")
    emit('connected', {
        'message': 'Connected to AarogyaFlow',
        'exotel': 'Ready to make emergency calls'
    })

@socketio.on('trigger_socket_emergency')
def handle_socket_emergency(data):
    """Full emergency flow via WebSocket with Exotel integration"""
    sid = request.sid
    
    print(f"\n🚨 EMERGENCY TRIGGERED VIA WEBSOCKET")
    print(f"   Data: {data}")
    
    # Step 1-3: Trigger
    result = EmergencyManager.trigger_emergency(
        data.get('user_id', 4),
        data
    )
    
    if 'error' in result:
        emit('error', result, room=sid)
        return
    
    emergency_id = result['emergency_id']
    context = result['context']
    
    # Create room for this emergency
    join_room(f"emergency_{emergency_id}")
    active_emergencies[emergency_id] = {
        'sid': sid,
        'context': context,
        'step': 4,
        'exotel_call_initiated': False
    }
    
    emit('emergency_created', {
        **result,
        'exotel_status': 'ready'
    }, room=sid)
    
    # Step 4: Find doctors
    doctors = DoctorCoordinator.find_onboard_doctors(
        context['train_number'],
        context['coach_number']
    )
    
    if doctors:
        # Step 5: Alert first doctor
        doctor = doctors[0]
        alert_result = DoctorCoordinator.alert_doctor(doctor, context)
        
        emit('doctor_alerted', {
            'emergency_id': emergency_id,
            'doctor': doctor,
            'alert_result': alert_result
        }, room=f"emergency_{emergency_id}")
        
        # Simulate doctor response
        socketio.sleep(2)
        
        if DoctorCoordinator.check_doctor_response(doctor['id'], emergency_id):
            # Step 6: Connect
            connection = DoctorCoordinator.establish_connection(
                emergency_id, doctor['id'], 'good'
            )
            
            EmergencyManager.update_status(emergency_id, 'doctor_connected', doctor['id'])
            
            emit('doctor_connected', {
                'emergency_id': emergency_id,
                'doctor': doctor,
                'connection': connection
            }, room=f"emergency_{emergency_id}")
            
            # Step 10: Medical decision
            socketio.sleep(3)
            decision = RailwayDispatcher.make_medical_decision(
                emergency_id, context['symptoms'], doctor['id']
            )
            
            emit('medical_decision', decision, room=f"emergency_{emergency_id}")
            
            # Step 11: Dispatch medicine if needed
            if decision['decision']['type'] != 'emergency_intervention':
                dispatch = RailwayDispatcher.dispatch_medicine(
                    decision,
                    context
                )
                emit('medicine_dispatched', dispatch, room=f"emergency_{emergency_id}")
            
            # Step 7: Also alert railway
            railway = RailwayDispatcher.escalate_to_railway(context)
            emit('railway_alerted', railway, room=f"emergency_{emergency_id}")
            
            # Step 12: Station preparation
            preparation = RailwayDispatcher.prepare_station(
                context, decision['decision']
            )
            emit('station_preparation', preparation, room=f"emergency_{emergency_id}")
            
        else:
            # Doctor didn't respond, escalate
            print(f"👨‍⚕️ Doctor {doctor['name']} not responding - Escalating to Exotel")
            escalate_emergency(emergency_id, context, 1, sid)
    else:
        # No doctors found, escalate immediately to Exotel
        print(f"👨‍⚕️ No doctors found onboard - Escalating to Exotel")
        escalate_emergency(emergency_id, context, 1, sid)

def escalate_emergency(emergency_id, context, level, sid):
    """Handle escalation with Exotel integration"""
    if level == 1:
        emit('escalating', {
            'level': 1,
            'message': 'No onboard doctor found. Alerting Exotel emergency line...'
        }, room=f"emergency_{emergency_id}")
        
        # Step 7: Alert railway
        railway = RailwayDispatcher.escalate_to_railway(context)
        emit('railway_alerted', railway, room=f"emergency_{emergency_id}")
        
        # Step 8: Connect to online doctor via Exotel
        print(f"\n📞 INITIATING EXOTEL EMERGENCY CALL")
        print(f"   Emergency ID: {emergency_id}")
        print(f"   Train: {context['train_number']}")
        print(f"   Coach: {context['coach_number']}")
        print(f"   Symptoms: {context['symptoms']}")
        
        online = RailwayDispatcher.connect_online_doctor(context)
        
        if online['success']:
            EmergencyManager.update_status(emergency_id, 'exotel_call_initiated')
            
            # Update active emergency with Exotel call info
            if emergency_id in active_emergencies:
                active_emergencies[emergency_id]['exotel_call_initiated'] = True
                active_emergencies[emergency_id]['exotel_call_sid'] = online.get('exotel_call', {}).get('call_sid')
            
            emit('online_doctor_connected', {
                **online,
                'message': '📞 EXOTEL CALL INITIATED - Your phone is ringing!',
                'call_info': {
                    'doctor': 'Dr. Sovyam',
                    'phone': '+918093644331',
                    'status': 'ringing',
                    'exotel_number': os.getenv('EXOTEL_EXOPHONE', '022-EXOTEL')
                }
            }, room=f"emergency_{emergency_id}")
            
            # Step 10: Medical decision
            socketio.sleep(3)
            decision = RailwayDispatcher.make_medical_decision(
                emergency_id, 
                context['symptoms'], 
                online['doctor']['id']
            )
            emit('medical_decision', decision, room=f"emergency_{emergency_id}")
            
            # Step 11: Dispatch medicine if needed
            if decision['decision']['type'] != 'emergency_intervention':
                dispatch = RailwayDispatcher.dispatch_medicine(
                    decision,
                    context
                )
                emit('medicine_dispatched', dispatch, room=f"emergency_{emergency_id}")
            
            # Step 12: Station prep
            preparation = RailwayDispatcher.prepare_station(
                context, 
                decision['decision']
            )
            emit('station_preparation', preparation, room=f"emergency_{emergency_id}")
            
            # Send test SMS as confirmation
            try:
                sms_result = exotel_service.send_emergency_sms(
                    to_number=os.getenv('YOUR_PERSONAL_NUMBER', '+918093644331'),
                    message=f"🚨 AAROGYAFLOW EMERGENCY {emergency_id}\nTrain: {context['train_number']} Coach: {context['coach_number']}\nSymptoms: {context['symptoms'][:100]}...\nExotel call initiated - Check your phone!",
                    doctor_name="Dr. Sovyam"
                )
                if sms_result.get('success'):
                    print(f"📱 Emergency SMS sent to doctor")
            except Exception as e:
                print(f"⚠️ SMS sending failed: {e}")
                
        else:
            # All failed
            emit('all_escalation_failed', {
                'message': 'Exotel call failed. Please call emergency number manually.',
                'emergency_id': emergency_id,
                'emergency_number': os.getenv('YOUR_PERSONAL_NUMBER', '+918093644331')
            }, room=f"emergency_{emergency_id}")
    
    elif level == 2:
        emit('escalating', {
            'level': 2,
            'message': 'Exotel call initiated - Your phone is ringing...'
        }, room=f"emergency_{emergency_id}")
        
        # This is just a fallback - we already called Exotel in level 1
        online = RailwayDispatcher.connect_online_doctor(context)
        
        if online['success']:
            EmergencyManager.update_status(emergency_id, 'exotel_call_connected')
            emit('online_doctor_connected', online, room=f"emergency_{emergency_id}")
            
            socketio.sleep(2)
            decision = RailwayDispatcher.make_medical_decision(
                emergency_id, context['symptoms'], online['doctor']['id']
            )
            emit('medical_decision', decision, room=f"emergency_{emergency_id}")
            
            if decision['decision']['type'] != 'emergency_intervention':
                dispatch = RailwayDispatcher.dispatch_medicine(
                    decision,
                    context
                )
                emit('medicine_dispatched', dispatch, room=f"emergency_{emergency_id}")
            
            preparation = RailwayDispatcher.prepare_station(context, decision['decision'])
            emit('station_preparation', preparation, room=f"emergency_{emergency_id}")
        else:
            emit('all_escalation_failed', {
                'message': 'All escalation paths failed. Dial emergency number immediately.',
                'emergency_id': emergency_id,
                'emergency_number': os.getenv('YOUR_PERSONAL_NUMBER', '+918093644331')
            }, room=f"emergency_{emergency_id}")

@socketio.on('doctor_accept')
def handle_doctor_accept(data):
    """Doctor accepts emergency"""
    emergency_id = data['emergency_id']
    doctor_id = data['doctor_id']
    
    EmergencyManager.update_status(emergency_id, 'doctor_accepted', doctor_id)
    
    emit('doctor_accepted_broadcast', {
        'emergency_id': emergency_id,
        'doctor_id': doctor_id,
        'message': 'Doctor has accepted the emergency'
    }, room=f"emergency_{emergency_id}")

@socketio.on('exotel_test_call')
def handle_exotel_test(data):
    """Test Exotel call"""
    sid = request.sid
    
    print(f"\n📞 EXOTEL TEST CALL INITIATED")
    
    result = exotel_service.make_emergency_call(
        patient_number='+911234567890',
        doctor_name='Dr. Sovyam (Test)'
    )
    
    emit('exotel_test_result', {
        'success': result.get('success', False),
        'message': '📞 Your phone should be ringing now!' if result.get('success') else '❌ Call failed',
        'details': result
    }, room=sid)

# ==================== RUN SERVER ====================

if __name__ == '__main__':
    # Print Exotel configuration status
    print("\n" + "="*60)
    print("📞 EXOTEL TELECOM INTEGRATION STATUS")
    print("="*60)
    
    if os.getenv('EXOTEL_ACCOUNT_SID'):
        print(f"✅ Exotel Account: {os.getenv('EXOTEL_ACCOUNT_SID')[:8]}...")
        print(f"✅ Exotel Virtual Number: {os.getenv('EXOTEL_EXOPHONE', 'Not set')}")
        print(f"✅ Doctor Phone: {os.getenv('YOUR_PERSONAL_NUMBER', '+918093644331')}")
        print(f"✅ Exotel Status: READY - Emergency calls will ring on your phone!")
    else:
        print("⚠️ Exotel credentials not found. Calls will be simulated.")
        print("   Add to .env: EXOTEL_ACCOUNT_SID, EXOTEL_API_KEY, EXOTEL_API_TOKEN, EXOTEL_EXOPHONE")
    
    print("\n" + "="*60)
    print("🚀 AAROGYAFLOW EMERGENCY SYSTEM STARTING...")
    print("="*60)
    print("📡 WebSocket: ws://localhost:5000")
    print("🌐 REST API: http://localhost:5000")
    print("📞 Exotel: ACTIVE - Your phone will ring on emergency!")
    print("="*60 + "\n")
    
    socketio.run(app, host='0.0.0.0', port=5000, debug=True)