import chromadb
from sentence_transformers import SentenceTransformer
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

CHROMA_PATH = Path(__file__).resolve().parent.parent.parent / 'chroma_db'
COLLECTION_NAME = 'scam_database'

_client = None
_collection = None
_embedder = None

SCAM_DATASET = [
    {
        'token': 'SQUID',
        'description': 'Squid Game token rug pull. Investors could buy but not sell. Developers disappeared with $3.38M.',
        'indicators': 'No sell function, anonymous team, rapid price increase, liquidity drain'
    },
    {
        'token': 'SAFEMOON',
        'description': 'High transaction fees (10%), liquidity locked but team had backdoor access.',
        'indicators': 'Excessive fees, centralized control, misleading marketing'
    },
    {
        'token': 'TITANIUM',
        'description': 'Fake partnerships and team members. Exit scam after raising $21M in ICO.',
        'indicators': 'Fake team, fabricated partnerships, no working product'
    },
    {
        'token': 'BITCONNECT',
        'description': 'Ponzi scheme promising unrealistic returns. Collapsed losing investors $2B.',
        'indicators': 'Guaranteed returns, pyramid structure, no transparency'
    },
    {
        'token': 'ONECOIN',
        'description': 'Fake cryptocurrency with no blockchain. Multi-level marketing scam worth $4B.',
        'indicators': 'No blockchain, MLM structure, centralized control'
    },
    {
        'token': 'SAVEDROID',
        'description': 'Team faked exit scam as marketing stunt after ICO, lost community trust.',
        'indicators': 'Poor communication, unprofessional behavior, trust issues'
    },
    {
        'token': 'PINCOIN',
        'description': 'Vietnamese ICO scam promising 40% monthly returns. $660M stolen.',
        'indicators': 'Unrealistic returns, Ponzi structure, disappeared team'
    },
    {
        'token': 'CENTRA',
        'description': 'Fake Visa/Mastercard partnerships. Founders arrested for fraud.',
        'indicators': 'Fake partnerships, celebrity endorsements, no product'
    },
]

def initialize_rag():
    global _client, _collection, _embedder
    
    if _collection is not None:
        return _collection
    
    try:
        CHROMA_PATH.mkdir(parents=True, exist_ok=True)
        
        _client = chromadb.PersistentClient(path=str(CHROMA_PATH))
        
        _embedder = SentenceTransformer('all-MiniLM-L6-v2')
        
        try:
            _collection = _client.get_collection(name=COLLECTION_NAME)
            logger.info("Loaded existing scam database collection")
        except:
            _collection = _client.create_collection(name=COLLECTION_NAME)
            seed_scam_database()
            logger.info("Created and seeded new scam database collection")
        
        return _collection
        
    except Exception as e:
        logger.error(f"Error initializing RAG: {str(e)}")
        return None

def seed_scam_database():
    global _collection, _embedder
    
    try:
        documents = []
        metadatas = []
        ids = []
        
        for idx, scam in enumerate(SCAM_DATASET):
            doc_text = f"{scam['token']}: {scam['description']} Indicators: {scam['indicators']}"
            documents.append(doc_text)
            metadatas.append(scam)
            ids.append(f"scam_{idx}")
        
        embeddings = _embedder.encode(documents).tolist()
        
        _collection.add(
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas,
            ids=ids
        )
        
        logger.info(f"Seeded {len(SCAM_DATASET)} scam records into database")
        
    except Exception as e:
        logger.error(f"Error seeding scam database: {str(e)}")

def retrieve_similar_scams(token_data, features, top_k=3):
    try:
        collection = initialize_rag()
        
        if collection is None:
            return [], 0.0
        
        query_text = f"""
        Token: {token_data.get('symbol', 'Unknown')}
        Age: {features.get('age_hours', 0)} hours
        Liquidity: ${features.get('liquidity_usd', 0)}
        Volume: ${features.get('volume_24h', 0)}
        Price Change: {features.get('price_change_24h', 0)}%
        Low Liquidity: {features.get('low_liquidity', False)}
        High Volatility: {features.get('high_volatility', False)}
        New Token: {features.get('is_new_token', False)}
        """
        
        query_embedding = _embedder.encode([query_text])[0].tolist()
        
        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k
        )
        
        similar_scams = []
        if results and results['metadatas'] and len(results['metadatas']) > 0:
            for metadata, distance in zip(results['metadatas'][0], results['distances'][0]):
                similarity = 1 - distance
                similar_scams.append({
                    'token': metadata['token'],
                    'description': metadata['description'],
                    'indicators': metadata['indicators'],
                    'similarity': round(similarity, 4)
                })
        
        if similar_scams:
            avg_similarity = sum(s['similarity'] for s in similar_scams) / len(similar_scams)
            rag_risk_score = avg_similarity
        else:
            rag_risk_score = 0.0
        
        logger.info(f"Retrieved {len(similar_scams)} similar scams, RAG risk: {rag_risk_score}")
        return similar_scams, round(rag_risk_score, 4)
        
    except Exception as e:
        logger.error(f"Error in RAG retrieval: {str(e)}")
        return [], 0.0
