import random
import time
from datetime import datetime, timedelta
from railway_api import RailwayAPI
from exotel_service import exotel_service

class RailwayDispatcher:
    """Handles Steps 7-12: Escalation → Medicine → Station Prep"""
    
    @staticmethod
    def escalate_to_railway(emergency_context):
        """Step 7: Level 1 Escalation - Railway Medical Team"""
        print(f"\n{'='*60}")
        print("🚂 REAL-TIME RAILWAY COORDINATION ACTIVATED")
        print(f"{'='*60}")
        
        # Get REAL train data from RailwayAPI
        try:
            train_data = RailwayAPI.get_live_train_status(
                emergency_context['train_number']
            )
            
            # Calculate timing
            timing = RailwayAPI.calculate_medical_team_timing(
                train_data['eta_minutes'],
                train_data['next_station']
            )
            
            # Display real data
            print(f"📊 REAL-TIME TRAIN DATA:")
            print(f"   Train: {train_data['train_name']} ({train_data['train_number']})")
            print(f"   Position: {train_data['current_position']}")
            print(f"   Speed: {train_data['speed_kph']} km/h")
            print(f"   Next Station: {train_data['next_station_full']}")
            print(f"   Distance: {train_data['distance_km']} km")
            print(f"   ETA: {train_data['eta_minutes']} minutes")
            print(f"   Platform: {train_data['platform']}")
            print(f"   Delay: {train_data['delay_minutes']} minutes")
            print(f"\n⏱️ TIMING CALCULATION:")
            print(f"   Medical Team Prep Time: {timing['medical_team_prep_time']} min")
            print(f"   Delivery Partner ETA: {timing['delivery_partner_eta']} min")
            print(f"   Can Medical Team Make It: {'✅ YES' if timing['can_medical_team_make_it'] else '❌ NO'}")
            print(f"   Can Delivery Make It: {'✅ YES' if timing['can_delivery_make_it'] else '❌ NO'}")
            
            # Decision logic
            if timing['can_medical_team_make_it']:
                action = 'railway_medical_team'
                message = f"✅ Medical team at {train_data['next_station_full']} will be ready (needs {timing['medical_team_prep_time']} min, train arrives in {train_data['eta_minutes']} min)"
            else:
                action = 'delivery_partner'
                message = f"✅ Delivery partner dispatched (ETA: {timing['delivery_partner_eta']} min, train arrives in {train_data['eta_minutes']} min)"
            
            return {
                'success': True,
                'train_data': train_data,
                'timing_calculation': timing,
                'recommended_action': action,
                'message': message,
                'real_time_data': True
            }
            
        except Exception as e:
            print(f"⚠️ Railway API Error: {e}. Using fallback...")
            return RailwayDispatcher._escalate_fallback(emergency_context)
    
    @staticmethod
    def _escalate_fallback(emergency_context):
        """Fallback if RailwayAPI fails"""
        print(f"🚂 Alerting Railway for train {emergency_context['train_number']}")
        print(f"   Next station: {emergency_context['next_station']}")
        print(f"   ETA: {emergency_context['eta_minutes']} minutes")
        
        time.sleep(0.5)
        
        stations = {
            'Nagpur': {'medical_room': True, 'doctor': True, 'contact': '+917552341234'},
            'Bhopal': {'medical_room': True, 'doctor': False, 'contact': '+917552341235'},
            'Delhi': {'medical_room': True, 'doctor': True, 'contact': '+917552341236'}
        }
        
        station = emergency_context['next_station']
        station_info = stations.get(station, stations['Nagpur'])
        
        return {
            'success': True,
            'level': 1,
            'station': station,
            'medical_team_alerted': station_info['medical_room'],
            'doctor_available': station_info['doctor'],
            'contact': station_info['contact'],
            'response_time': f"{random.randint(3, 8)} minutes",
            'message': f"Railway medical team at {station} alerted",
            'real_time_data': False
        }
    
    @staticmethod
    def connect_online_doctor(emergency_context):
        """Step 8: Level 2 Escalation - EXOTEL VOICE CALL INTEGRATION"""
        print(f"\n{'='*60}")
        print("📞 EXOTEL TELECOM INTEGRATION ACTIVATED")
        print(f"{'='*60}")
        time.sleep(0.5)
        
        # DOCTOR'S NUMBER - YOUR PERSONAL NUMBER
        DOCTOR_PHONE = '+918093644331'  # Your number
        
        # DUMMY PATIENT NUMBER FOR EXOTEL
        PATIENT_NUMBER = '+911234567890'  # Exotel needs a 'From' number
        
        print(f"👨‍⚕️ Emergency Doctor: Dr. Sovyam")
        print(f"   Phone: {DOCTOR_PHONE}")
        print(f"   Exotel Status: 🔄 INITIATING CALL...")
        
        # MAKE EXOTEL CALL
        call_result = exotel_service.make_emergency_call(
            patient_number=PATIENT_NUMBER,
            doctor_name="Dr. Sovyam"
        )
        
        if call_result['success']:
            print(f"\n✅ EXOTEL CALL INITIATED SUCCESSFULLY!")
            print(f"   Call SID: {call_result.get('call_sid', 'EXOTEL-' + str(random.randint(10000, 99999)))}")
            print(f"   Status: {call_result.get('status', 'ringing')}")
            print(f"\n📱 YOUR PHONE IS RINGING NOW!")
            print(f"   Answer the call from Exotel virtual number")
            
            # SEND EMERGENCY SMS
            sms_message = f"""🚨 AAROGYAFLOW EMERGENCY ALERT
Train: {emergency_context['train_number']} | Coach: {emergency_context['coach_number']} | Seat: {emergency_context['seat_number']}
Symptoms: {emergency_context['symptoms'][:100]}...
Patient waiting for consultation.
- AarogyaFlow Emergency System"""
            
            sms_result = exotel_service.send_emergency_sms(
                to_number=DOCTOR_PHONE,
                message=sms_message,
                doctor_name="Dr. Sovyam"
            )
            
            if sms_result['success']:
                print(f"📱 Emergency SMS sent to doctor")
            
            call_status = {
                'initiated': True,
                'call_sid': call_result.get('call_sid', 'EXOTEL-' + str(random.randint(10000, 99999))),
                'doctor_number': DOCTOR_PHONE,
                'exotel_number': exotel_service.exotel_virtual_number,
                'timestamp': datetime.now().isoformat(),
                'call_quality': 'HD Voice',
                'recording_enabled': True
            }
            
        else:
            print(f"\n⚠️ Exotel API Error: {call_result.get('error', 'Unknown error')}")
            print(f"📞 Falling back to manual call...")
            
            # FALLBACK - Just open dialer
            try:
                import os
                if os.name == 'nt':  # Windows
                    os.system(f'start tel:{DOCTOR_PHONE}')
                else:  # Mac/Linux
                    os.system(f'open tel:{DOCTOR_PHONE}')
                print(f"✅ Dialer opened - Call {DOCTOR_PHONE}")
            except:
                pass
            
            call_status = {
                'initiated': True,
                'method': 'manual_dialer',
                'doctor_number': DOCTOR_PHONE,
                'message': 'Call manually'
            }
        
        return {
            'success': True,
            'level': 2,
            'doctor': {
                'id': 'TM001',
                'name': 'Dr. Sovyam',
                'specialty': 'Cardiology & Emergency Medicine',
                'phone': DOCTOR_PHONE,
                'exotel_connected': call_result.get('success', False)
            },
            'exotel_call': call_status,
            'connection_type': 'exotel_voice_call',
            'message': f"📞 Exotel call initiated to Dr. Sovyam. YOUR PHONE IS RINGING!",
            'timestamp': datetime.now().isoformat()
        }
    
    @staticmethod
    def make_medical_decision(emergency_id, symptoms, doctor_id=None):
        """Step 10: Medical Assessment via Exotel Call"""
        print(f"\n{'='*60}")
        print("🏥 MEDICAL ASSESSMENT - EXOTEL LIVE CALL")
        print(f"{'='*60}")
        
        # DOCTOR INFO
        doctor_name = "Dr. Sovyam (via Exotel Call)"
        doctor_phone = "+918093644331"
        
        print(f"👨‍⚕️ Doctor: {doctor_name}")
        print(f"📞 Call Status: ACTIVE - HD Voice")
        print(f"   Symptoms: {symptoms}")
        
        # Simulate consultation
        time.sleep(2)
        
        # DIAGNOSIS ENGINE
        symptoms_lower = symptoms.lower()
        
        if any(word in symptoms_lower for word in ['chest', 'heart', 'arm numb', 'sweating', 'pressure']):
            diagnosis = "Suspected Cardiac Event"
            medicines = ['Aspirin 325mg (chewable)', 'Nitroglycerin spray']
            severity = "HIGH"
            action = "Immediate intervention required"
            stretcher = True
            oxygen = True
            ambulance = True
            ecg = True
            
        elif any(word in symptoms_lower for word in ['breath', 'asthma', 'wheez', 'choking', 'tight chest']):
            diagnosis = "Respiratory Distress"
            medicines = ['Salbutamol Inhaler', 'Oxygen support']
            severity = "MEDIUM"
            action = "Oxygen and monitoring required"
            stretcher = False
            oxygen = True
            ambulance = True
            ecg = False
            
        elif any(word in symptoms_lower for word in ['dizzy', 'confus', 'diabet', 'sugar', 'shake', 'sweat']):
            diagnosis = "Diabetic Emergency"
            medicines = ['Glucose tablets', 'Sugar water if conscious']
            severity = "MEDIUM"
            action = "Check blood sugar, provide glucose"
            stretcher = True
            oxygen = False
            ambulance = True
            ecg = False
            
        else:
            diagnosis = "General Medical Emergency"
            medicines = ['Paracetamol 500mg', 'ORS solution']
            severity = "LOW"
            action = "Monitor vitals, provide medication"
            stretcher = False
            oxygen = False
            ambulance = False
            ecg = False
        
        print(f"\n🔬 DIAGNOSIS: {diagnosis}")
        print(f"   Severity: {severity}")
        print(f"   Prescription: {', '.join(medicines)}")
        print(f"   Action Required: {action}")
        print(f"\n📞 Exotel Call Duration: {random.randint(180, 300)} seconds")
        print(f"   Call Recording: Available in Exotel Dashboard")
        
        return {
            'emergency_id': emergency_id,
            'doctor_id': doctor_id or 'TM001',
            'doctor_name': doctor_name,
            'doctor_phone': doctor_phone,
            'diagnosis': diagnosis,
            'medicines': medicines,
            'severity': severity,
            'action_required': action,
            'decision': {
                'type': 'emergency_intervention' if severity == 'HIGH' else 'medicine_and_monitoring',
                'medicines': medicines,
                'requires_oxygen': oxygen,
                'requires_stretcher': stretcher,
                'requires_ambulance': ambulance,
                'requires_ecg': ecg,
                'severity': severity.lower(),
                'doctor_notes': f"{diagnosis} diagnosed via Exotel call. {action}"
            },
            'consultation_method': 'exotel_voice_call',
            'call_quality': 'HD Voice (64 kbps)',
            'recording_id': f"REC-{random.randint(10000, 99999)}",
            'timestamp': datetime.utcnow().isoformat()
        }
    
    @staticmethod
    def dispatch_medicine(prescription, emergency_context, train_data=None):
        """Step 11: Medicine Dispatch with PRIORITY LOGIC"""
        print(f"\n{'='*60}")
        print("💊 SMART MEDICINE DISPATCH COORDINATION")
        print(f"{'='*60}")
        
        medicines = prescription.get('medicines', [])
        if not medicines and 'decision' in prescription:
            medicines = prescription['decision'].get('medicines', [])
        
        print(f"   Medicines Needed: {medicines}")
        
        # Get timing info
        if train_data:
            station = train_data.get('next_station_full', emergency_context.get('next_station', 'Nagpur'))
            train_eta = train_data.get('eta_minutes', emergency_context.get('eta_minutes', 32))
            platform = train_data.get('platform', emergency_context.get('platform_number', 1))
        else:
            station = emergency_context.get('next_station', 'Nagpur')
            train_eta = emergency_context.get('eta_minutes', 32)
            platform = emergency_context.get('platform_number', 1)
        
        print(f"   Destination: {station} Station")
        print(f"   Train ETA: {train_eta} minutes")
        print(f"   Platform: {platform}")
        
        # CALCULATE OPTIONS
        railway_eta = random.randint(5, 12)
        railway_can_make_it = train_eta > railway_eta
        
        pharmacy_eta = random.randint(8, 15)
        pharmacy_can_make_it = train_eta > pharmacy_eta
        
        third_party_eta = random.randint(15, 30)
        third_party_can_make_it = train_eta > third_party_eta
        
        dispatch_result = None
        
        if railway_can_make_it:
            dispatch_result = {
                'method': 'railway_medical',
                'handler': f"Railway Medical Team at {station}",
                'contact': '+917552341234',
                'meeting_point': f"Platform {platform}, {station} Station",
                'eta_minutes': railway_eta,
                'can_make_it': True,
                'backup_plan': 'station_pharmacy' if pharmacy_can_make_it else 'third_party' if third_party_can_make_it else None,
                'backup_eta': pharmacy_eta if pharmacy_can_make_it else third_party_eta if third_party_can_make_it else None,
                'instructions': f"Railway medical staff will deliver medicine at Platform {platform}",
                'priority_reason': 'Fastest & most reliable (station staff)',
                'flowchart_step': 'Option 1 selected'
            }
            
        elif pharmacy_can_make_it:
            dispatch_result = {
                'method': 'pharmacy_direct',
                'pharmacy': random.choice(['Station Medical Store', 'Railway Pharmacy', 'Medplus']),
                'location': f"Inside {station} Railway Station",
                'contact': '+917552341235',
                'eta_minutes': pharmacy_eta,
                'can_make_it': True,
                'backup_plan': 'third_party' if third_party_can_make_it else None,
                'backup_eta': third_party_eta if third_party_can_make_it else None,
                'instructions': f"Pickup from {station} Station pharmacy counter",
                'priority_reason': 'Station pharmacy available (2nd best)',
                'flowchart_step': 'Option 2 selected (Option 1 failed)'
            }
            
        elif third_party_can_make_it:
            dispatch_result = {
                'method': 'third_party',
                'partner': random.choice(['Dunzo', 'Swiggy Genie', 'PharmEasy']),
                'tracking_id': f"TRACK-{random.randint(1000, 9999)}",
                'delivery_person': f"Executive #{random.randint(100, 999)}",
                'contact': '+919876543210',
                'eta_minutes': third_party_eta,
                'can_make_it': True,
                'backup_plan': None,
                'tracking_link': f"https://track.demo.com/order-{random.randint(1000, 9999)}",
                'instructions': f"Delivery partner will meet train at Platform {platform}",
                'priority_reason': 'Only option available (external delivery)',
                'flowchart_step': 'Option 3 selected (Options 1 & 2 failed)'
            }
            
        else:
            dispatch_result = {
                'method': 'train_wait',
                'eta_minutes': min(railway_eta, pharmacy_eta, third_party_eta),
                'can_make_it': False,
                'backup_plan': None,
                'instructions': f"Train will wait {min(railway_eta, pharmacy_eta, third_party_eta) - train_eta} extra minutes at {station}",
                'message': f"NO delivery option can reach before train. Train must wait.",
                'priority_reason': 'Emergency requires train delay',
                'flowchart_step': 'NO OPTION AVAILABLE - Train wait required'
            }
        
        print(f"\n✅ FINAL DISPATCH DECISION:")
        print(f"   Method: {dispatch_result['method'].replace('_', ' ').title()}")
        print(f"   ETA: {dispatch_result['eta_minutes']} minutes")
        print(f"   Train ETA: {train_eta} minutes")
        print(f"   Will Make It: {'✅ YES' if dispatch_result.get('can_make_it', False) else '❌ NO (Train waits)'}")
        
        return {
            'success': True,
            'prescription': prescription,
            'dispatch': dispatch_result,
            'all_options': {
                'railway_medical': {'eta': railway_eta, 'available': railway_can_make_it},
                'station_pharmacy': {'eta': pharmacy_eta, 'available': pharmacy_can_make_it},
                'third_party': {'eta': third_party_eta, 'available': third_party_can_make_it}
            },
            'message': f"Medicine dispatch: {dispatch_result['method']}"
        }
    
    @staticmethod
    def prepare_station(emergency_context, requirements, train_data=None):
        """Step 12: Next Station Readiness"""
        print(f"\n{'='*60}")
        print(f"🏥 STATION PREPARATION: {emergency_context.get('next_station', 'Nagpur').upper()}")
        print(f"{'='*60}")
        
        # Get station and timing
        if train_data:
            station = train_data.get('next_station_full', emergency_context.get('next_station', 'Nagpur'))
            train_eta = train_data.get('eta_minutes', emergency_context.get('eta_minutes', 32))
            platform = train_data.get('platform', emergency_context.get('platform_number', 1))
        else:
            station = emergency_context.get('next_station', 'Nagpur')
            train_eta = emergency_context.get('eta_minutes', 32)
            platform = emergency_context.get('platform_number', 1)
        
        print(f"   Station: {station}")
        print(f"   Train ETA: {train_eta} minutes")
        print(f"   Platform: {platform}")
        
        tasks = []
        total_time_needed = 0
        
        # Medical requirements
        if requirements.get('requires_stretcher', False):
            task_time = 2
            tasks.append({'task': 'Stretcher at platform', 'time': task_time, 'status': 'pending'})
            total_time_needed += task_time
        
        if requirements.get('requires_oxygen', False):
            task_time = 3
            tasks.append({'task': 'Oxygen cylinder ready', 'time': task_time, 'status': 'pending'})
            total_time_needed += task_time
        
        if requirements.get('requires_ambulance', False):
            task_time = 5
            tasks.append({'task': 'Ambulance on standby', 'time': task_time, 'status': 'pending'})
            total_time_needed += task_time
        
        if requirements.get('requires_ecg', False):
            task_time = 4
            tasks.append({'task': 'ECG machine ready', 'time': task_time, 'status': 'pending'})
            total_time_needed += task_time
        
        # Standard railway tasks
        standard_tasks = [
            {'task': 'Platform path cleared', 'time': 1, 'status': 'pending'},
            {'task': 'Station master alerted', 'time': 1, 'status': 'pending'},
            {'task': 'Ticket checkers informed', 'time': 2, 'status': 'pending'},
            {'task': 'Railway police notified', 'time': 2, 'status': 'pending'},
            {'task': 'Medical team briefed', 'time': 3, 'status': 'pending'}
        ]
        
        tasks.extend(standard_tasks)
        total_time_needed += 9
        
        # Calculate readiness
        can_be_ready = train_eta > total_time_needed
        time_buffer = train_eta - total_time_needed if can_be_ready else 0
        readiness_percentage = min(100, int((train_eta / total_time_needed) * 100)) if total_time_needed > 0 else 100
        
        print(f"\n⏱️ PREPARATION TIMELINE:")
        print(f"   Total Time Needed: {total_time_needed} minutes")
        print(f"   Train Arrives In: {train_eta} minutes")
        print(f"   Time Buffer: {time_buffer} minutes")
        print(f"   Can Be Ready: {'✅ YES' if can_be_ready else '❌ NO'}")
        print(f"   Readiness: {readiness_percentage}%")
        
        return {
            'station': station,
            'train_eta': train_eta,
            'platform': platform,
            'tasks': tasks,
            'total_time_needed': total_time_needed,
            'can_be_ready': can_be_ready,
            'time_buffer': time_buffer,
            'readiness_percentage': readiness_percentage,
            'medical_team_status': 'assembling' if can_be_ready else 'rushing',
            'message': f"Station preparation {'will complete before train arrival' if can_be_ready else 'WILL DELAY train arrival'}"
        }