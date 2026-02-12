import React, { useState, useEffect } from 'react';
import socketService from '../services/socketService';
import './RailwayCoordination.css';

function RailwayCoordination() {
  const [trainData, setTrainData] = useState(null);
  const [stationPrep, setStationPrep] = useState(null);
  const [medicineDispatch, setMedicineDispatch] = useState(null);

  useEffect(() => {
    socketService.on('railway_alerted', (data) => {
      if (data.train_data) {
        setTrainData(data.train_data);
      }
    });

    socketService.on('station_preparation', (data) => {
      setStationPrep(data);
    });

    socketService.on('medicine_dispatched', (data) => {
      setMedicineDispatch(data);
    });
  }, []);

  if (!trainData && !stationPrep && !medicineDispatch) {
    return (
      <div className="railway-coordination">
        <h3>🚂 Railway Coordination</h3>
        <div className="empty-state">
          <p>Awaiting railway coordination data...</p>
          <p className="hint">Trigger an emergency to see real-time train tracking</p>
        </div>
      </div>
    );
  }

  return (
    <div className="railway-coordination">
      <h3>🚂 Railway Coordination</h3>
      
      {trainData && (
        <div className="train-info-card">
          <div className="train-header">
            <h4>{trainData.train_name}</h4>
            <span className="train-number">{trainData.train_number}</span>
          </div>
          
          <div className="train-details">
            <div className="detail-item">
              <span className="label">Current Position:</span>
              <span className="value">{trainData.current_position}</span>
            </div>
            <div className="detail-item">
              <span className="label">Next Station:</span>
              <span className="value highlight">{trainData.next_station}</span>
            </div>
            <div className="detail-item">
              <span className="label">ETA:</span>
              <span className="value">{trainData.eta_minutes} minutes</span>
            </div>
            <div className="detail-item">
              <span className="label">Platform:</span>
              <span className="value">Platform {trainData.platform}</span>
            </div>
          </div>
        </div>
      )}

      {medicineDispatch && (
        <div className="medicine-card">
          <h4>💊 Medicine Dispatch</h4>
          <div className="dispatch-info">
            <div className="dispatch-method">
              <span className="method-label">Method:</span>
              <span className="method-value">{medicineDispatch.dispatch.method}</span>
            </div>
            <div className="dispatch-eta">
              <span className="eta-label">Delivery ETA:</span>
              <span className="eta-value">{medicineDispatch.dispatch.eta_minutes} min</span>
            </div>
            <div className="dispatch-status">
              <span className="status-label">Status:</span>
              <span className={`status-value ${medicineDispatch.dispatch.can_make_it ? 'success' : 'warning'}`}>
                {medicineDispatch.dispatch.can_make_it ? 'Will arrive before train' : 'Train may need to wait'}
              </span>
            </div>
          </div>
        </div>
      )}

      {stationPrep && (
        <div className="station-card">
          <h4>🏥 Station Preparation</h4>
          <div className="station-info">
            <div className="station-name">
              <span className="label">Station:</span>
              <span className="value">{stationPrep.station}</span>
            </div>
            <div className="preparation-status">
              <span className="label">Readiness:</span>
              <div className="progress-bar">
                <div 
                  className="progress-fill"
                  style={{ width: `${stationPrep.readiness_percentage}%` }}
                ></div>
              </div>
              <span className="percentage">{stationPrep.readiness_percentage}%</span>
            </div>
            <div className="eta-status">
              <span className="label">Train Arrives In:</span>
              <span className="value">{stationPrep.train_eta} minutes</span>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default RailwayCoordination;