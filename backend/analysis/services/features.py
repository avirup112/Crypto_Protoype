import time
import logging

logger = logging.getLogger(__name__)

def engineer_features(token_data):
    if not token_data:
        return None
    
    try:
        current_time = int(time.time())
        created_at = token_data.get('created_at', current_time)
        
        age_seconds = current_time - created_at
        age_hours = age_seconds / 3600
        
        liquidity = token_data.get('liquidity_usd', 0)
        volume_24h = token_data.get('volume_24h', 0)
        price_change_24h = token_data.get('price_change_24h', 0)
        
        liquidity_ratio = 1.0 if liquidity > 100000 else liquidity / 100000
        
        volume_liquidity_ratio = 0
        if liquidity > 0:
            volume_liquidity_ratio = volume_24h / liquidity
        
        features = {
            'age_hours': round(age_hours, 2),
            'liquidity_usd': liquidity,
            'volume_24h': volume_24h,
            'price_change_24h': price_change_24h,
            'liquidity_ratio': round(liquidity_ratio, 4),
            'volume_liquidity_ratio': round(volume_liquidity_ratio, 4),
            'is_new_token': age_hours < 24,
            'low_liquidity': liquidity < 10000,
            'high_volatility': abs(price_change_24h) > 50,
        }
        
        logger.info(f"Engineered features for token: {token_data.get('symbol', 'Unknown')}")
        return features
        
    except Exception as e:
        logger.error(f"Error engineering features: {str(e)}")
        return None
