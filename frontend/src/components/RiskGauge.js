import React from 'react';
import './RiskGauge.css';

const RiskGauge = ({ score, riskLevel }) => {
  const percentage = score * 100;
  
  const getRiskColor = () => {
    if (riskLevel === 'low') return '#28a745';
    if (riskLevel === 'medium') return '#ffc107';
    if (riskLevel === 'high') return '#fd7e14';
    return '#dc3545';
  };

  const getRiskEmoji = () => {
    if (riskLevel === 'low') return '✅';
    if (riskLevel === 'medium') return '⚠️';
    if (riskLevel === 'high') return '🚨';
    return '☠️';
  };

  return (
    <div className="risk-gauge">
      <div className="gauge-header">
        <h3>Risk Assessment</h3>
        <span className="risk-emoji">{getRiskEmoji()}</span>
      </div>
      <div className="gauge-container">
        <svg viewBox="0 0 200 120" className="gauge-svg">
          <path
            d="M 20 100 A 80 80 0 0 1 180 100"
            fill="none"
            stroke="#e0e0e0"
            strokeWidth="20"
            strokeLinecap="round"
          />
          <path
            d="M 20 100 A 80 80 0 0 1 180 100"
            fill="none"
            stroke={getRiskColor()}
            strokeWidth="20"
            strokeLinecap="round"
            strokeDasharray={`${percentage * 2.51} 251`}
            className="gauge-fill"
          />
          <text x="100" y="90" textAnchor="middle" className="gauge-score">
            {(score * 100).toFixed(0)}
          </text>
          <text x="100" y="110" textAnchor="middle" className="gauge-label">
            Risk Score
          </text>
        </svg>
      </div>
      <div className="risk-level" style={{ color: getRiskColor() }}>
        {riskLevel.toUpperCase()} RISK
      </div>
    </div>
  );
};

export default RiskGauge;
