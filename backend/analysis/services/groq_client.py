from groq import Groq
from django.conf import settings
import logging

logger = logging.getLogger(__name__)

_client = None

def get_groq_client():
    global _client
    if _client is None:
        api_key = settings.GROQ_API_KEY
        if not api_key:
            logger.warning("GROQ_API_KEY not set")
            return None
        _client = Groq(api_key=api_key)
    return _client

def generate_completion(prompt, model="llama3-8b-8192", max_tokens=500):
    try:
        client = get_groq_client()
        
        if client is None:
            return "LLM explanation unavailable: API key not configured"
        
        chat_completion = client.chat.completions.create(
            messages=[
                {
                    "role": "system",
                    "content": "You are a crypto security analyst expert. Provide clear, concise analysis of potential scams and rug pulls."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            model=model,
            max_tokens=max_tokens,
            temperature=0.7,
        )
        
        response = chat_completion.choices[0].message.content
        logger.info("Generated LLM explanation")
        return response
        
    except Exception as e:
        logger.error(f"Error generating LLM completion: {str(e)}")
        return f"LLM explanation unavailable: {str(e)}"
