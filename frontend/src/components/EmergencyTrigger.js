import React, { useState } from 'react';
import socketService from '../services/socketService';
import './EmergencyTrigger.css';

function EmergencyTrigger() {
  const [formData, setFormData] = useState({
    user_id: 4,
    train_number: '12952',
    coach_number: 'B3',
    seat_number: '45',
    symptoms: 'Chest pain and difficulty breathing'
  });
  const [loading, setLoading] = useState(false);
  const [emergencyId, setEmergencyId] = useState(null);

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
  };

  const triggerEmergency = () => {
    setLoading(true);
    setEmergencyId(null);
    
    // Clear any existing listeners first
    socketService.disconnect();
    
    // Connect fresh
    socketService.connect();
    
    // Set up listeners
    socketService.on('emergency_created', (data) => {
      setEmergencyId(data.emergency_id);
      setLoading(false);
      
      // AUTO-CALL YOUR TEAMMATE
      setTimeout(() => {
        window.open(`tel:+918093644331`, '_blank');
      }, 1000);
    });

    socketService.on('error', (data) => {
      alert(`Error: ${data.error}`);
      setLoading(false);
    });

    // Trigger the emergency
    socketService.triggerEmergency(formData);
  };

  return (
    <div className="emergency-trigger">
      <h2>🚨 SOS EMERGENCY</h2>
      <p className="subtitle">Trigger medical emergency on train</p>
      
      <div className="form-section">
        <div className="input-group">
          <label>Train Number</label>
          <input type="text" name="train_number" value={formData.train_number} onChange={handleChange} />
        </div>
        
        <div className="coach-seat">
          <div className="input-group">
            <label>Coach</label>
            <input type="text" name="coach_number" value={formData.coach_number} onChange={handleChange} />
          </div>
          <div className="input-group">
            <label>Seat</label>
            <input type="text" name="seat_number" value={formData.seat_number} onChange={handleChange} />
          </div>
        </div>
        
        <div className="input-group">
          <label>Symptoms</label>
          <textarea name="symptoms" value={formData.symptoms} onChange={handleChange} rows="3" />
        </div>
      </div>

      <button className="sos-button" onClick={triggerEmergency} disabled={loading}>
        {loading ? (
          <>
            <span className="pulse-dot"></span> TRIGGERING...
          </>
        ) : (
          '🚨 TRIGGER EMERGENCY'
        )}
      </button>

      {emergencyId && (
        <div className="success-message">
          <div className="success-icon">✅</div>
          <div>
            <p><strong>Emergency ID:</strong> {emergencyId}</p>
            <p className="call-info">📞 Calling Dr. Sovyam (+918093644331)...</p>
          </div>
        </div>
      )}
    </div>
  );
}

export default EmergencyTrigger;