import logging

logger = logging.getLogger(__name__)

WEIGHTS = {
    'ml_score': 0.35,
    'graph_score': 0.30,
    'rag_score': 0.35,
}

def fuse_risk_scores(ml_score, graph_score, rag_score):
    try:
        final_score = (
            WEIGHTS['ml_score'] * ml_score +
            WEIGHTS['graph_score'] * graph_score +
            WEIGHTS['rag_score'] * rag_score
        )
        
        final_score = max(0.0, min(1.0, final_score))
        
        if final_score < 0.3:
            risk_level = 'low'
        elif final_score < 0.5:
            risk_level = 'medium'
        elif final_score < 0.75:
            risk_level = 'high'
        else:
            risk_level = 'critical'
        
        logger.info(f"Risk fusion: ML={ml_score}, Graph={graph_score}, RAG={rag_score} -> Final={final_score} ({risk_level})")
        
        return round(final_score, 4), risk_level
        
    except Exception as e:
        logger.error(f"Error in risk fusion: {str(e)}")
        return 0.5, 'medium'
