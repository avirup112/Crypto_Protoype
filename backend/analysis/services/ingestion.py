import requests
from django.core.cache import cache
from django.conf import settings
import logging

logger = logging.getLogger(__name__)

CACHE_TIMEOUT = 600

def fetch_token_data(token_address):
    cache_key = f"token_data_{token_address}"
    cached_data = cache.get(cache_key)
    
    if cached_data:
        logger.info(f"Cache hit for token: {token_address}")
        return cached_data
    
    try:
        url = f"{settings.DEXSCREENER_API_URL}/{token_address}"
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        
        if data and 'pairs' in data and len(data['pairs']) > 0:
            pair = data['pairs'][0]
            
            token_data = {
                'address': token_address,
                'name': pair.get('baseToken', {}).get('name', ''),
                'symbol': pair.get('baseToken', {}).get('symbol', ''),
                'chain': pair.get('chainId', ''),
                'price_usd': float(pair.get('priceUsd', 0)),
                'liquidity_usd': float(pair.get('liquidity', {}).get('usd', 0)),
                'volume_24h': float(pair.get('volume', {}).get('h24', 0)),
                'price_change_24h': float(pair.get('priceChange', {}).get('h24', 0)),
                'created_at': pair.get('pairCreatedAt', 0),
                'dex': pair.get('dexId', ''),
                'pair_address': pair.get('pairAddress', ''),
            }
            
            cache.set(cache_key, token_data, CACHE_TIMEOUT)
            logger.info(f"Fetched and cached token data: {token_address}")
            
            return token_data
        else:
            logger.warning(f"No pair data found for token: {token_address}")
            return None
            
    except requests.RequestException as e:
        logger.error(f"Error fetching token data for {token_address}: {str(e)}")
        return None
    except Exception as e:
        logger.error(f"Unexpected error in fetch_token_data: {str(e)}")
        return None
