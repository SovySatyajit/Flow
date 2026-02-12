import React, { useState, useEffect } from 'react';
import socketService from '../services/socketService';
import './TrainTracking.css';

function TrainTracking() {
  const [trainData, setTrainData] = useState(null);
  const [speed, setSpeed] = useState(85);
  const [distance, setDistance] = useState(120);
  const [eta, setEta] = useState(32);
  const [calling, setCalling] = useState(false);

  useEffect(() => {
    const interval = setInterval(() => {
      setSpeed(prev => {
        const change = Math.random() * 4 - 2;
        return Math.max(70, Math.min(110, prev + change));
      });
      setDistance(prev => Math.max(0, prev - (speed / 60)));
      setEta(Math.round(distance / (speed / 60)));
    }, 3000);

    socketService.on('railway_alerted', (data) => {
      if (data.train_data) {
        setTrainData(data.train_data);
        setEta(data.train_data.eta_minutes);
      }
    });

    return () => clearInterval(interval);
  }, [speed, distance]);

  // ✅ EXOTEL CALL FUNCTION - THIS CALLS YOUR PHONE!
  const callDoctorViaExotel = async () => {
    setCalling(true);
    
    try {
      const response = await fetch('http://localhost:5000/api/exotel/call', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          patient_number: '+911234567890', // Dummy number
          doctor_name: 'Dr. Sovyam'
        })
      });
      
      const data = await response.json();
      
      if (data.success) {
        alert('📞 EXOTEL CALL INITIATED! Your phone is ringing NOW!');
        console.log('✅ Exotel Call SID:', data.call_sid);
      } else {
        // Fallback - open dialer
        window.open('tel:+918093644331', '_blank');
        alert('📱 Dialer opened - Please call Dr. Sovyam');
      }
    } catch (error) {
      console.error('❌ Exotel call failed:', error);
      // Fallback - open dialer
      window.open('tel:+918093644331', '_blank');
      alert('📱 Dialer opened - Please call Dr. Sovyam');
    } finally {
      setCalling(false);
    }
  };

  const getTrainPosition = () => {
    if (!trainData) return 'Approaching Nagpur';
    return trainData.current_position || 'Between Bhopal and Nagpur';
  };

  return (
    <div className="train-tracking">
      <div className="tracking-header">
        <h3>🚂 LIVE TRAIN TRACKING</h3>
        <div className="live-badge">
          <span className="live-dot"></span>
          LIVE
        </div>
      </div>
      
      <div className="train-card">
        <div className="train-info">
          <div className="train-name">
            <span className="icon">🚅</span>
            <div>
              <h4>Rajdhani Express</h4>
              <p className="train-number">12952 • Rajdhani Route</p>
            </div>
          </div>
          
          <div className="tracking-details">
            <div className="detail-card">
              <div className="detail-icon">📍</div>
              <div>
                <div className="detail-label">Current Position</div>
                <div className="detail-value">{getTrainPosition()}</div>
              </div>
            </div>
            
            <div className="detail-card">
              <div className="detail-icon">⏱️</div>
              <div>
                <div className="detail-label">Next Station</div>
                <div className="detail-value highlight">Nagpur</div>
                <div className="eta">ETA: {eta} minutes</div>
              </div>
            </div>
            
            <div className="detail-card">
              <div className="detail-icon">⚡</div>
              <div>
                <div className="detail-label">Current Speed</div>
                <div className="detail-value">{speed.toFixed(0)} km/h</div>
                <div className="speed-bar">
                  <div className="speed-fill" style={{ width: `${((speed - 70) / 40) * 100}%` }}></div>
                </div>
              </div>
            </div>
            
            <div className="detail-card">
              <div className="detail-icon">📏</div>
              <div>
                <div className="detail-label">Distance to Station</div>
                <div className="detail-value">{distance.toFixed(1)} km</div>
              </div>
            </div>
          </div>
        </div>
        
        <div className="progress-container">
          <div className="progress-bar-train">
            <div 
              className="progress-fill-train" 
              style={{ width: `${100 - (distance / 150) * 100}%` }}
            ></div>
            <div className="progress-marker" style={{ left: `${100 - (distance / 150) * 100}%` }}>
              <div className="marker-dot"></div>
              <div className="marker-label">Train</div>
            </div>
          </div>
          <div className="progress-labels">
            <span>Bhopal</span>
            <span>Nagpur</span>
          </div>
        </div>
      </div>
      
      {/* ✅ THIS IS YOUR BUTTON - CALLS EXOTEL */}
      <div className="call-action">
        <h4>📞 Emergency Doctor Contact</h4>
        <div className="action-buttons">
          <button 
            className="action-btn exotel-call" 
            onClick={callDoctorViaExotel}
            disabled={calling}
          >
            {calling ? (
              <>
                <span className="loading-spinner-small"></span>
                Calling...
              </>
            ) : (
              <>
                <span className="btn-icon">📞</span>
                Call Dr. Sovyam (Exotel)
              </>
            )}
          </button>
          
          <button 
            className="action-btn whatsapp" 
            onClick={() => window.open('https://wa.me/918093644331', '_blank')}
          >
            <span className="btn-icon">💬</span>
            WhatsApp
          </button>
        </div>
        <p className="call-info">
          ⚡ Exotel Enterprise Voice • Your phone will ring instantly
        </p>
      </div>
    </div>
  );
}

export default TrainTracking;