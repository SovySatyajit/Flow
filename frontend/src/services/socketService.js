import io from 'socket.io-client';

class SocketService {
  constructor() {
    this.socket = null;
    this.callbacks = {};
  }

  connect() {
    if (this.socket) return;
    
    this.socket = io('http://localhost:5000');
    
    this.socket.on('connect', () => {
      console.log('✅ Connected to AarogyaFlow backend');
      console.log('📞 Exotel Telecom: READY');
      if (this.callbacks.onConnect) this.callbacks.onConnect();
    });

    // ========== EXOTEL TELECOM EVENTS ==========
    this.socket.on('online_doctor_connected', (data) => {
      console.log('📞 EXOTEL CALL INITIATED - Your phone is ringing!');
      if (this.callbacks.onExotelCallInitiated) this.callbacks.onExotelCallInitiated(data);
      
      // Auto-open phone dialer as fallback
      setTimeout(() => {
        if (data.doctor && data.doctor.phone) {
          window.open(`tel:${data.doctor.phone}`, '_blank');
        }
      }, 1000);
    });

    this.socket.on('exotel_call_update', (data) => {
      console.log(`📞 Exotel Call Status: ${data.status}`);
      if (this.callbacks.onExotelCallUpdate) this.callbacks.onExotelCallUpdate(data);
    });

    this.socket.on('exotel_test_result', (data) => {
      console.log('📞 Exotel Test Result:', data.message);
      if (this.callbacks.onExotelTestResult) this.callbacks.onExotelTestResult(data);
    });

    // ========== EMERGENCY FLOW EVENTS ==========
    this.socket.on('emergency_created', (data) => {
      console.log(`🚨 Emergency Created: ${data.emergency_id}`);
      console.log(`📞 Exotel Status: ${data.exotel_status || 'ready'}`);
      if (this.callbacks.onEmergencyCreated) this.callbacks.onEmergencyCreated(data);
    });

    this.socket.on('doctor_alerted', (data) => {
      console.log(`👨‍⚕️ Doctor Alerted: ${data.doctor?.name}`);
      if (this.callbacks.onDoctorAlerted) this.callbacks.onDoctorAlerted(data);
    });

    this.socket.on('doctor_connected', (data) => {
      console.log(`📞 Doctor Connected via ${data.connection?.connection_type || 'WebRTC'}`);
      if (this.callbacks.onDoctorConnected) this.callbacks.onDoctorConnected(data);
    });

    this.socket.on('medical_decision', (data) => {
      console.log(`🏥 Medical Decision: ${data.diagnosis || data.decision?.type}`);
      if (this.callbacks.onMedicalDecision) this.callbacks.onMedicalDecision(data);
    });

    this.socket.on('railway_alerted', (data) => {
      console.log(`🚂 Railway Alerted: ${data.train_data?.next_station || data.station}`);
      if (this.callbacks.onRailwayAlerted) this.callbacks.onRailwayAlerted(data);
    });

    this.socket.on('medicine_dispatched', (data) => {
      console.log(`💊 Medicine Dispatched: ${data.dispatch?.method}`);
      if (this.callbacks.onMedicineDispatched) this.callbacks.onMedicineDispatched(data);
    });

    this.socket.on('station_preparation', (data) => {
      console.log(`🏥 Station Ready: ${data.station} - ${data.readiness_percentage}%`);
      if (this.callbacks.onStationPrep) this.callbacks.onStationPrep(data);
    });

    this.socket.on('escalating', (data) => {
      console.log(`⚠️ Escalating: ${data.message}`);
      if (this.callbacks.onEscalating) this.callbacks.onEscalating(data);
    });

    this.socket.on('all_escalation_failed', (data) => {
      console.log(`❌ All Escalation Failed: ${data.message}`);
      console.log(`📞 Emergency Number: ${data.emergency_number || '+918093644331'}`);
      if (this.callbacks.onAllFailed) this.callbacks.onAllFailed(data);
    });

    this.socket.on('error', (data) => {
      console.error('❌ Socket Error:', data);
      if (this.callbacks.onError) this.callbacks.onError(data);
    });

    this.socket.on('disconnect', () => {
      console.log('❌ Disconnected from backend');
      if (this.callbacks.onDisconnect) this.callbacks.onDisconnect();
    });
  }

  // ========== EMERGENCY METHODS ==========
  triggerEmergency(data) {
    if (!this.socket) this.connect();
    console.log('🚨 Triggering emergency with Exotel integration...');
    this.socket.emit('trigger_socket_emergency', data);
  }

  doctorAccept(emergencyId, doctorId) {
    this.socket.emit('doctor_accept', { 
      emergency_id: emergencyId, 
      doctor_id: doctorId 
    });
    console.log(`👨‍⚕️ Doctor ${doctorId} accepted emergency ${emergencyId}`);
  }

  // ========== EXOTEL METHODS ==========
  testExotelCall() {
    if (!this.socket) this.connect();
    console.log('📞 Testing Exotel call... Your phone should ring!');
    this.socket.emit('exotel_test_call');
  }

  initiateExotelCall(patientNumber, doctorName) {
    if (!this.socket) this.connect();
    this.socket.emit('initiate_exotel_call', {
      patient_number: patientNumber || '+911234567890',
      doctor_name: doctorName || 'Dr. Sovyam'
    });
    console.log('📞 Initiating Exotel emergency call...');
  }

  // ========== EVENT LISTENER METHODS ==========
  on(event, callback) {
    this.callbacks[event] = callback;
  }

  off(event) {
    delete this.callbacks[event];
  }

  // ========== CONNECTION METHODS ==========
  disconnect() {
    if (this.socket) {
      this.socket.disconnect();
      this.socket = null;
      console.log('🔌 Disconnected from AarogyaFlow backend');
    }
  }

  reconnect() {
    this.disconnect();
    this.connect();
    console.log('🔄 Reconnecting to AarogyaFlow backend...');
  }

  // ========== STATUS METHODS ==========
  getConnectionStatus() {
    return {
      connected: this.socket?.connected || false,
      id: this.socket?.id || null
    };
  }
}

export default new SocketService();