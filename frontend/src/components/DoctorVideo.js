import React, { useState } from 'react';
import './DoctorVideo.css';

function DoctorVideo() {
  const [isConnected, setIsConnected] = useState(false);
  const [doctorInfo, setDoctorInfo] = useState(null);
  const [callActive, setCallActive] = useState(false);

  
  // Simulate doctor connection
  const simulateDoctorConnect = () => {
    const doctor = {
      name: "Dr. Sovyam",
      specialty: "Cardiology & Emergency Medicine",
      phone: "+918093644331",
      videoLink: "https://meet.google.com/abc-sovyam-hack"
    };
    
    setDoctorInfo(doctor);
    setIsConnected(true);
    
    // Auto-start call after 2 seconds
    setTimeout(() => {
      setCallActive(true);
    }, 2000);
  };

  const endCall = () => {
    setCallActive(false);
    setIsConnected(false);
    setDoctorInfo(null);
  };

  return (
    <div className="doctor-video">
      <h3>🎥 Live Doctor Consultation</h3>
      
      {!isConnected ? (
        <div className="connection-prompt">
          <div className="prompt-icon">👨‍⚕️</div>
          <p>Waiting for doctor connection...</p>
          <button 
            onClick={simulateDoctorConnect}
            className="simulate-btn"
          >
            Simulate Doctor Connection
          </button>
        </div>
      ) : (
        <>
          <div className="doctor-info-card">
            <div className="doctor-avatar">DR</div>
            <div className="doctor-details">
              <h4>{doctorInfo.name}</h4>
              <p>{doctorInfo.specialty}</p>
              <div className="contact-info">
                <span>📞 {doctorInfo.phone}</span>
                <span>🔗 <a href={doctorInfo.videoLink} target="_blank" rel="noreferrer">
                  Join Video Call
                </a></span>
              </div>
            </div>
          </div>

          {callActive ? (
            <div className="video-call-active">
              <div className="video-container">
                <div className="video-feed doctor-feed">
                  <div className="video-placeholder">
                    <div className="live-badge">
                      <span className="live-dot"></span>
                      LIVE
                    </div>
                    <div className="video-label">Dr. {doctorInfo.name}</div>
                  </div>
                </div>
                
                <div className="video-feed patient-feed">
                  <div className="video-placeholder">
                    <div className="video-label">Patient - Coach B3</div>
                    <div className="connection-quality">
                      <span className="quality-dot excellent"></span>
                      Excellent Connection
                    </div>
                  </div>
                </div>
              </div>

              <div className="call-controls">
                <button className="control-btn mute">
                  <span className="icon">🔇</span>
                  Mute
                </button>
                <button className="control-btn video">
                  <span className="icon">📹</span>
                  Video Off
                </button>
                <button className="control-btn end-call" onClick={endCall}>
                  <span className="icon">📞</span>
                  End Call
                </button>
              </div>

              <div className="call-stats">
                <div className="stat">
                  <span className="stat-label">Duration:</span>
                  <span className="stat-value">03:45</span>
                </div>
                <div className="stat">
                  <span className="stat-label">Connection:</span>
                  <span className="stat-value quality">Excellent</span>
                </div>
                <div className="stat">
                  <span className="stat-label">Network:</span>
                  <span className="stat-value">Adaptive Video+Audio</span>
                </div>
              </div>
            </div>
          ) : (
            <div className="call-pending">
              <p>Doctor connected. Starting video call...</p>
              <div className="loading-spinner"></div>
            </div>
          )}
        </>
      )}
    </div>
  );
}

export default DoctorVideo;