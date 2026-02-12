import React, { useEffect } from 'react';
import socketService from './services/socketService';
import EpicHeader from './components/EpicHeader';
import EmergencyTrigger from './components/EmergencyTrigger';
import TrainTracking from './components/TrainTracking';
import DoctorVideo from './components/DoctorVideo';
import RealTimeStatus from './components/RealTimeStatus';
import './App.css';

function App() {
  useEffect(() => {
    socketService.connect();
    return () => {
      socketService.disconnect();
    };
  }, []);

  return (
    <div className="App">
      <EpicHeader />
      
      <main className="App-main">
        <div className="dashboard-grid">
          {/* Left Column - Emergency & Tracking */}
          <div className="dashboard-column left">
            <div className="card emergency-section">
              <EmergencyTrigger />
            </div>
            
            <div className="card tracking-section">
              <TrainTracking />
            </div>
          </div>
          
          {/* Middle Column - Doctor & Exotel */}
          <div className="dashboard-column middle">
            <div className="card doctor-section">
              <DoctorVideo />
            </div>
            
          </div>
          
          {/* Right Column - Live Status */}
          <div className="dashboard-column right">
            <div className="card status-section">
              <RealTimeStatus />
            </div>
          </div>
        </div>
      </main>

      <footer className="App-footer">
        <div className="footer-content">
          <div className="footer-section">
            <h4>AAROGYAFLOW</h4>
            <p>Real-time medical emergency response system</p>
          </div>
          <div className="footer-section">
            <h4>Powered By</h4>
            <p>Exotel • Indian Railways API • WebRTC • AI</p>
          </div>
          <div className="footer-section">
            <h4>Emergency Contact</h4>
            <p>📞 +91 80936 44331 | 🚨 Live 24/7 Support</p>
          </div>
        </div>
        <div className="footer-bottom">
          <p>© 2024 AarogyaFlow | Hackathon Project | Production Grade Emergency System</p>
        </div>
      </footer>
    </div>
  );
}

export default App;