import pickle
import os
import numpy as np
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

MODEL_PATH = Path(__file__).resolve().parent.parent.parent / 'ml_models' / 'isolation_forest.pkl'

_model = None

def load_model():
    global _model
    if _model is not None:
        return _model
    
    try:
        if os.path.exists(MODEL_PATH):
            with open(MODEL_PATH, 'rb') as f:
                _model = pickle.load(f)
            logger.info(f"Model loaded from {MODEL_PATH}")
            return _model
        else:
            logger.warning(f"Model file not found at {MODEL_PATH}, using fallback")
            return None
    except Exception as e:
        logger.error(f"Error loading model: {str(e)}")
        return None

def predict_anomaly(features):
    try:
        model = load_model()
        
        feature_vector = [
            features.get('age_hours', 0),
            features.get('liquidity_usd', 0),
            features.get('volume_24h', 0),
            features.get('price_change_24h', 0),
            features.get('liquidity_ratio', 0),
            features.get('volume_liquidity_ratio', 0),
        ]
        
        X = np.array([feature_vector])
        
        if model is not None:
            prediction = model.predict(X)[0]
            anomaly_score = model.score_samples(X)[0]
            
            is_anomaly = prediction == -1
            
            normalized_score = 1 / (1 + np.exp(anomaly_score))
            
            ml_risk_score = normalized_score if is_anomaly else normalized_score * 0.5
        else:
            ml_risk_score = calculate_fallback_score(features)
        
        ml_risk_score = max(0.0, min(1.0, ml_risk_score))
        
        logger.info(f"ML anomaly prediction: {ml_risk_score}")
        return round(ml_risk_score, 4)
        
    except Exception as e:
        logger.error(f"Error in anomaly prediction: {str(e)}")
        return calculate_fallback_score(features)

def calculate_fallback_score(features):
    score = 0.0
    
    if features.get('age_hours', 0) < 24:
        score += 0.2
    
    if features.get('liquidity_usd', 0) < 10000:
        score += 0.3
    
    if abs(features.get('price_change_24h', 0)) > 50:
        score += 0.2
    
    if features.get('volume_liquidity_ratio', 0) > 5:
        score += 0.2
    
    if features.get('volume_liquidity_ratio', 0) < 0.1:
        score += 0.1
    
    return min(score, 1.0)
