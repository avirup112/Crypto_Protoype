import React, { useState } from 'react';
import Navbar from '../components/Navbar';
import RiskGauge from '../components/RiskGauge';
import { analysisAPI } from '../services/api';
import './Dashboard.css';

const Dashboard = () => {
  const [tokenAddress, setTokenAddress] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [analysis, setAnalysis] = useState(null);

  const handleAnalyze = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    setAnalysis(null);

    try {
      const response = await analysisAPI.analyzeToken(tokenAddress);
      setAnalysis(response.data);
    } catch (err) {
      setError(err.response?.data?.error || 'Analysis failed. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleMarkScam = async () => {
    if (!analysis) return;

    const reason = prompt('Please provide a reason for marking this as a scam:');
    if (!reason) return;

    try {
      await analysisAPI.markScam({
        token_address: analysis.token_address,
        token_name: analysis.token_name,
        token_symbol: analysis.token_symbol,
        reason: reason,
        evidence: analysis.features,
      });
      alert('Token marked as scam successfully!');
    } catch (err) {
      alert('Failed to mark as scam: ' + (err.response?.data?.error || 'Unknown error'));
    }
  };

  return (
    <div>
      <Navbar />
      <div className="container">
        <div className="dashboard-header">
          <h1>🔍 Token Analysis Dashboard</h1>
          <p>Enter a token address to analyze for scam and rug pull risks</p>
        </div>

        <div className="card">
          <form onSubmit={handleAnalyze} className="analyze-form">
            <div className="input-group">
              <label>Token Contract Address</label>
              <input
                type="text"
                value={tokenAddress}
                onChange={(e) => setTokenAddress(e.target.value)}
                placeholder="0x..."
                required
              />
            </div>
            <button type="submit" className="btn btn-primary" disabled={loading}>
              {loading ? 'Analyzing...' : 'Analyze Token'}
            </button>
          </form>
          {error && <div className="error">{error}</div>}
        </div>

        {loading && <div className="loading">🔄 Analyzing token... This may take a few seconds.</div>}

        {analysis && (
          <>
            <div className="results-grid">
              <div className="card">
                <RiskGauge score={analysis.final_score} riskLevel={analysis.risk_level} />
              </div>

              <div className="card">
                <h3>📊 Token Information</h3>
                <div className="info-grid">
                  <div className="info-item">
                    <span className="info-label">Symbol:</span>
                    <span className="info-value">{analysis.token_symbol || 'N/A'}</span>
                  </div>
                  <div className="info-item">
                    <span className="info-label">Name:</span>
                    <span className="info-value">{analysis.token_name || 'N/A'}</span>
                  </div>
                  <div className="info-item">
                    <span className="info-label">Chain:</span>
                    <span className="info-value">{analysis.chain || 'N/A'}</span>
                  </div>
                  <div className="info-item">
                    <span className="info-label">Address:</span>
                    <span className="info-value address">{analysis.token_address}</span>
                  </div>
                </div>
              </div>
            </div>

            <div className="card">
              <h3>🎯 Risk Scores Breakdown</h3>
              <div className="scores-grid">
                <div className="score-item">
                  <div className="score-label">ML Anomaly Score</div>
                  <div className="score-bar">
                    <div 
                      className="score-fill" 
                      style={{ width: `${analysis.ml_score * 100}%`, background: '#667eea' }}
                    ></div>
                  </div>
                  <div className="score-value">{(analysis.ml_score * 100).toFixed(1)}%</div>
                </div>
                <div className="score-item">
                  <div className="score-label">Graph Risk Score</div>
                  <div className="score-bar">
                    <div 
                      className="score-fill" 
                      style={{ width: `${analysis.graph_score * 100}%`, background: '#764ba2' }}
                    ></div>
                  </div>
                  <div className="score-value">{(analysis.graph_score * 100).toFixed(1)}%</div>
                </div>
                <div className="score-item">
                  <div className="score-label">Historical Similarity Score</div>
                  <div className="score-bar">
                    <div 
                      className="score-fill" 
                      style={{ width: `${analysis.rag_score * 100}%`, background: '#f093fb' }}
                    ></div>
                  </div>
                  <div className="score-value">{(analysis.rag_score * 100).toFixed(1)}%</div>
                </div>
              </div>
            </div>

            <div className="card">
              <h3>🤖 AI Explanation</h3>
              <div className="explanation">
                {analysis.explanation}
              </div>
            </div>

            {analysis.similar_scams && analysis.similar_scams.length > 0 && (
              <div className="card">
                <h3>⚠️ Similar Historical Scams</h3>
                <div className="scams-list">
                  {analysis.similar_scams.map((scam, index) => (
                    <div key={index} className="scam-item">
                      <div className="scam-header">
                        <strong>{scam.token}</strong>
                        <span className="similarity-badge">
                          {(scam.similarity * 100).toFixed(0)}% similar
                        </span>
                      </div>
                      <p>{scam.description}</p>
                      <p className="scam-indicators"><strong>Indicators:</strong> {scam.indicators}</p>
                    </div>
                  ))}
                </div>
              </div>
            )}

            <div className="card">
              <button onClick={handleMarkScam} className="btn btn-danger btn-block">
                🚨 Mark as Scam
              </button>
            </div>
          </>
        )}
      </div>
    </div>
  );
};

export default Dashboard;
