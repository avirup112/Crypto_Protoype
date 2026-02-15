import React, { useState, useEffect } from 'react';
import Navbar from '../components/Navbar';
import { analysisAPI } from '../services/api';
import './History.css';

const History = () => {
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    fetchHistory();
  }, []);

  const fetchHistory = async () => {
    try {
      const response = await analysisAPI.getHistory();
      setHistory(response.data);
    } catch (err) {
      setError('Failed to load history');
    } finally {
      setLoading(false);
    }
  };

  const getRiskColor = (riskLevel) => {
    const colors = {
      low: '#28a745',
      medium: '#ffc107',
      high: '#fd7e14',
      critical: '#dc3545',
    };
    return colors[riskLevel] || '#6c757d';
  };

  const formatDate = (dateString) => {
    const date = new Date(dateString);
    return date.toLocaleString();
  };

  return (
    <div>
      <Navbar />
      <div className="container">
        <div className="history-header">
          <h1>📜 Analysis History</h1>
          <p>View your previous token analyses</p>
        </div>

        {loading && <div className="loading">Loading history...</div>}
        {error && <div className="error">{error}</div>}

        {!loading && history.length === 0 && (
          <div className="card">
            <p style={{ textAlign: 'center', color: '#666' }}>
              No analysis history yet. Start by analyzing a token!
            </p>
          </div>
        )}

        <div className="history-grid">
          {history.map((item) => (
            <div key={item.id} className="history-card">
              <div className="history-header-row">
                <div>
                  <h3>{item.token_symbol || 'Unknown'}</h3>
                  <p className="token-name">{item.token_name || 'N/A'}</p>
                </div>
                <div 
                  className="risk-badge" 
                  style={{ background: getRiskColor(item.risk_level) }}
                >
                  {item.risk_level.toUpperCase()}
                </div>
              </div>

              <div className="history-details">
                <div className="detail-row">
                  <span className="detail-label">Chain:</span>
                  <span>{item.chain || 'N/A'}</span>
                </div>
                <div className="detail-row">
                  <span className="detail-label">Final Score:</span>
                  <span>{(item.final_score * 100).toFixed(1)}%</span>
                </div>
                <div className="detail-row">
                  <span className="detail-label">ML Score:</span>
                  <span>{(item.ml_score * 100).toFixed(1)}%</span>
                </div>
                <div className="detail-row">
                  <span className="detail-label">Graph Score:</span>
                  <span>{(item.graph_score * 100).toFixed(1)}%</span>
                </div>
                <div className="detail-row">
                  <span className="detail-label">RAG Score:</span>
                  <span>{(item.rag_score * 100).toFixed(1)}%</span>
                </div>
                <div className="detail-row">
                  <span className="detail-label">Analyzed:</span>
                  <span>{formatDate(item.analyzed_at)}</span>
                </div>
              </div>

              <div className="history-address">
                <strong>Address:</strong> {item.token_address}
              </div>

              {item.features && (
                <div className="history-features">
                  <strong>Key Metrics:</strong>
                  <ul>
                    <li>Age: {item.features.age_hours?.toFixed(1)} hours</li>
                    <li>Liquidity: ${item.features.liquidity_usd?.toLocaleString()}</li>
                    <li>24h Volume: ${item.features.volume_24h?.toLocaleString()}</li>
                  </ul>
                </div>
              )}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

export default History;
