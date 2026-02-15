from .groq_client import generate_completion
import logging

logger = logging.getLogger(__name__)

def generate_explanation(token_data, features, ml_score, graph_score, rag_score, final_score, risk_level, similar_scams):
    try:
        prompt = f"""
Analyze this cryptocurrency token for scam/rug pull risk:

Token Information:
- Symbol: {token_data.get('symbol', 'Unknown')}
- Name: {token_data.get('name', 'Unknown')}
- Chain: {token_data.get('chain', 'Unknown')}
- Address: {token_data.get('address', 'Unknown')}

Key Metrics:
- Age: {features.get('age_hours', 0):.2f} hours
- Liquidity: ${features.get('liquidity_usd', 0):,.2f}
- 24h Volume: ${features.get('volume_24h', 0):,.2f}
- 24h Price Change: {features.get('price_change_24h', 0):.2f}%
- Volume/Liquidity Ratio: {features.get('volume_liquidity_ratio', 0):.4f}

Risk Scores:
- ML Anomaly Score: {ml_score:.2f}
- Graph Risk Score: {graph_score:.2f}
- Historical Similarity Score: {rag_score:.2f}
- Final Risk Score: {final_score:.2f}
- Risk Level: {risk_level.upper()}

Similar Historical Scams:
{format_similar_scams(similar_scams)}

Provide a concise analysis (3-4 sentences) explaining:
1. The main risk factors identified
2. Why this token received this risk level
3. Specific red flags or concerns
4. Brief recommendation for investors
"""
        
        explanation = generate_completion(prompt, max_tokens=400)
        
        return explanation
        
    except Exception as e:
        logger.error(f"Error generating explanation: {str(e)}")
        return generate_fallback_explanation(features, final_score, risk_level)

def format_similar_scams(similar_scams):
    if not similar_scams:
        return "No similar historical scams found."
    
    formatted = []
    for scam in similar_scams[:3]:
        formatted.append(f"- {scam['token']}: {scam['description'][:100]}... (Similarity: {scam['similarity']:.2f})")
    
    return "\n".join(formatted)

def generate_fallback_explanation(features, final_score, risk_level):
    explanation = f"Risk Assessment: {risk_level.upper()} (Score: {final_score:.2f})\n\n"
    
    risk_factors = []
    
    if features.get('age_hours', 0) < 24:
        risk_factors.append("Very new token (less than 24 hours old)")
    
    if features.get('liquidity_usd', 0) < 10000:
        risk_factors.append(f"Low liquidity (${features.get('liquidity_usd', 0):,.2f})")
    
    if abs(features.get('price_change_24h', 0)) > 50:
        risk_factors.append(f"High volatility ({features.get('price_change_24h', 0):.2f}% change)")
    
    if features.get('volume_liquidity_ratio', 0) > 5:
        risk_factors.append("Unusually high volume relative to liquidity")
    
    if risk_factors:
        explanation += "Key Risk Factors:\n" + "\n".join(f"- {factor}" for factor in risk_factors)
    else:
        explanation += "No major red flags detected, but always exercise caution with cryptocurrency investments."
    
    explanation += f"\n\nRecommendation: "
    if risk_level == 'critical':
        explanation += "AVOID - High probability of scam or rug pull."
    elif risk_level == 'high':
        explanation += "HIGH RISK - Exercise extreme caution."
    elif risk_level == 'medium':
        explanation += "MODERATE RISK - Conduct thorough research before investing."
    else:
        explanation += "LOW RISK - Appears relatively safe, but always DYOR."
    
    return explanation
