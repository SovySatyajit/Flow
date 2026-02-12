import React, { useState, useEffect } from 'react';
import './EpicHeader.css';

function EpicHeader() {
  const [time, setTime] = useState(new Date());
  const [emergencies, setEmergencies] = useState(0);

  useEffect(() => {
    const timer = setInterval(() => setTime(new Date()), 1000);
    const emergencyTimer = setInterval(() => {
      setEmergencies(prev => Math.floor(Math.random() * 1000) + 852);
    }, 5000);
    
    return () => {
      clearInterval(timer);
      clearInterval(emergencyTimer);
    };
  }, []);

  return (
    <header className="epic-header">
      <div className="header-top">
        <div className="logo-section">
          <div className="logo-animation">
            <div className="pulse-ring"></div>
            <div className="logo-icon">🚑</div>
          </div>
          <div className="logo-text">
            <h1 className="main-logo">AAROGYA<span className="flow-text">FLOW</span></h1>
            <p className="tagline">REAL-TIME RAILWAY EMERGENCY RESPONSE SYSTEM</p>
          </div>
        </div>
        
        <div className="stats-section">
          <div className="stat-card">
            <div className="stat-icon">⚡</div>
            <div className="stat-info">
              <div className="stat-value">{emergencies.toLocaleString()}+</div>
              <div className="stat-label">Emergencies Handled</div>
            </div>
          </div>
          
          <div className="stat-card">
            <div className="stat-icon">👨‍⚕️</div>
            <div className="stat-info">
              <div className="stat-value">247</div>
              <div className="stat-label">Live Doctors</div>
            </div>
          </div>
          
          <div className="stat-card">
            <div className="stat-icon">🚂</div>
            <div className="stat-info">
              <div className="stat-value">12,500+</div>
              <div className="stat-label">Trains Covered</div>
            </div>
          </div>
          
          <div className="live-time">
            <div className="time">{time.toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'})}</div>
            <div className="date">{time.toLocaleDateString('en-IN', {weekday: 'long', day: 'numeric', month: 'long'})}</div>
          </div>
        </div>
      </div>
      
      <div className="header-bottom">
        <div className="mission-ticker">
          <div className="ticker-content">
            <span className="ticker-item">🚨 <strong>LIVE:</strong> Emergency at Rajdhani Express Coach B3</span>
            <span className="ticker-item">✅ <strong>RESOLVED:</strong> Passenger stabilized at Nagpur Station</span>
            <span className="ticker-item">👨‍⚕️ <strong>DOCTOR CONNECTED:</strong> Dr. Sovyam via Exotel Call</span>
            <span className="ticker-item">💊 <strong>MEDICINE DISPATCHED:</strong> Reaching in 15 minutes</span>
          </div>
        </div>
        
        <div className="system-status">
          <div className="status-item online">
            <span className="status-dot"></span>
            SYSTEM: <strong>OPERATIONAL</strong>
          </div>
          <div className="status-item doctors">
            <span className="status-dot"></span>
            DOCTORS: <strong>247 ONLINE</strong>
          </div>
          <div className="status-item railway">
            <span className="status-dot"></span>
            RAILWAY NETWORK: <strong>CONNECTED</strong>
          </div>
        </div>
      </div>
    </header>
  );
}

export default EpicHeader;