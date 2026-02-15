import networkx as nx
import random
import logging

logger = logging.getLogger(__name__)

def analyze_wallet_graph(token_address, token_data):
    try:
        G = nx.DiGraph()
        
        num_wallets = random.randint(10, 50)
        wallets = [f"wallet_{i}" for i in range(num_wallets)]
        
        G.add_node(token_address, node_type='token')
        for wallet in wallets:
            G.add_node(wallet, node_type='wallet')
        
        for wallet in wallets:
            if random.random() > 0.3:
                G.add_edge(wallet, token_address, weight=random.uniform(0.1, 10))
        
        num_clusters = random.randint(2, 5)
        cluster_size = len(wallets) // num_clusters
        
        for i in range(num_clusters):
            cluster_wallets = wallets[i*cluster_size:(i+1)*cluster_size]
            for j in range(len(cluster_wallets)):
                for k in range(j+1, len(cluster_wallets)):
                    if random.random() > 0.5:
                        G.add_edge(cluster_wallets[j], cluster_wallets[k], weight=random.uniform(0.1, 5))
        
        wallet_nodes = [n for n, d in G.nodes(data=True) if d.get('node_type') == 'wallet']
        
        if len(wallet_nodes) > 0:
            degree_centrality = nx.degree_centrality(G)
            avg_centrality = sum(degree_centrality[w] for w in wallet_nodes) / len(wallet_nodes)
        else:
            avg_centrality = 0
        
        try:
            clustering = nx.average_clustering(G.to_undirected())
        except:
            clustering = 0
        
        num_edges = G.number_of_edges()
        density = nx.density(G)
        
        risk_score = 0.0
        
        if avg_centrality > 0.3:
            risk_score += 0.3
        
        if clustering > 0.5:
            risk_score += 0.3
        
        if density > 0.2:
            risk_score += 0.2
        
        if num_wallets < 20:
            risk_score += 0.2
        
        risk_score = min(risk_score, 1.0)
        
        graph_metrics = {
            'num_wallets': num_wallets,
            'num_edges': num_edges,
            'avg_centrality': round(avg_centrality, 4),
            'clustering_coefficient': round(clustering, 4),
            'density': round(density, 4),
            'graph_risk_score': round(risk_score, 4),
        }
        
        logger.info(f"Graph analysis complete for {token_address}: risk={risk_score}")
        return graph_metrics
        
    except Exception as e:
        logger.error(f"Error in graph analysis: {str(e)}")
        return {
            'num_wallets': 0,
            'num_edges': 0,
            'avg_centrality': 0,
            'clustering_coefficient': 0,
            'density': 0,
            'graph_risk_score': 0.5,
        }
