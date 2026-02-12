import React, { useState, useEffect } from 'react';
import socketService from '../services/socketService';
import './RealTimeStatus.css';

function RealTimeStatus() {
  const [events, setEvents] = useState([]);
  const [currentStep, setCurrentStep] = useState('idle');

  useEffect(() => {
    // Initialize socket connection
    socketService.connect();
    
    // Set up event listeners
    const listeners = {
      emergency_created: (data) => addEvent('🚨 Emergency Created', data.context),
      doctor_alerted: (data) => addEvent('👨‍⚕️ Doctor Alerted', data.doctor),
      doctor_connected: (data) => addEvent('📞 Video Call Started', data),
      medical_decision: (data) => addEvent('🏥 Medical Diagnosis', data.decision),
      railway_alerted: (data) => addEvent('🚂 Railway Notified', data.train_data),
      medicine_dispatched: (data) => addEvent('💊 Medicine Dispatched', data.dispatch),
      station_preparation: (data) => addEvent('🏥 Station Ready', data),
      all_escalation_failed: (data) => addEvent('⚠️ All Escalation Failed', data)
    };

    // Attach listeners
    Object.entries(listeners).forEach(([event, callback]) => {
      socketService.on(event, (data) => {
        callback(data);
        setCurrentStep(event);
      });
    });

    return () => {
      socketService.disconnect();
    };
  }, []);

  const addEvent = (title, data) => {
    const newEvent = {
      id: Date.now(),
      title,
      time: new Date().toLocaleTimeString(),
      data: data ? JSON.stringify(data, null, 2) : ''
    };
    
    setEvents(prev => [newEvent, ...prev].slice(0, 10));
  };

  const getStepStatus = (step) => {
    const stepOrder = [
      'emergency_created',
      'doctor_alerted', 
      'doctor_connected',
      'medical_decision',
      'railway_alerted',
      'medicine_dispatched',
      'station_preparation'
    ];
    
    const currentIndex = stepOrder.indexOf(currentStep);
    const stepIndex = stepOrder.indexOf(step);
    
    if (stepIndex < currentIndex) return 'completed';
    if (stepIndex === currentIndex) return 'active';
    return 'pending';
  };

  const clearEvents = () => setEvents([]);

  return (
    <div className="real-time-status">
      <div className="header">
        <h3>🔄 Live Emergency Flow</h3>
        <button onClick={clearEvents} className="clear-btn">Clear</button>
      </div>

<div className="progress-steps">
  <div className={`step ${getStepStatus('emergency_created')}`}>
    <div className="step-icon">1</div>
    <span className="step-text">Emergency</span>
  </div>
  <div className={`step ${getStepStatus('doctor_alerted')}`}>
    <div className="step-icon">2</div>
    <span className="step-text">Find Doctor</span>
  </div>
  <div className={`step ${getStepStatus('doctor_connected')}`}>
    <div className="step-icon">3</div>
    <span className="step-text">Consultation</span>
  </div>
  <div className={`step ${getStepStatus('medical_decision')}`}>
    <div className="step-icon">4</div>
    <span className="step-text">Diagnosis</span>
  </div>
  <div className={`step ${getStepStatus('railway_alerted')}`}>
    <div className="step-icon">5</div>
    <span className="step-text">Railway Alert</span>
  </div>
  <div className={`step ${getStepStatus('medicine_dispatched')}`}>
    <div className="step-icon">6</div>
    <span className="step-text">Med Dispatch</span>
  </div>
  <div className={`step ${getStepStatus('station_preparation')}`}>
    <div className="step-icon">7</div>
    <span className="step-text">Station Ready</span>
  </div>
</div>

      <div className="events-container">
        {events.length === 0 ? (
          <div className="no-events">
            <p>No events yet. Trigger an emergency to see live updates.</p>
          </div>
        ) : (
          events.map(event => (
            <div key={event.id} className="event-card">
              <div className="event-header">
                <span className="event-title">{event.title}</span>
                <span className="event-time">{event.time}</span>
              </div>
              {event.data && (
                <pre className="event-data">{event.data}</pre>
              )}
            </div>
          ))
        )}
      </div>
    </div>
  );
}

export default RealTimeStatus;