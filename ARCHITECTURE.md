# 🏗️ System Architecture

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER BROWSER                             │
│                     http://localhost:3000                        │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             │ HTTP/REST
                             │
┌────────────────────────────▼────────────────────────────────────┐
│                      REACT FRONTEND                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │   Login/     │  │  Dashboard   │  │   History    │          │
│  │   Register   │  │   Analysis   │  │    Page      │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  API Service (Axios + JWT Interceptors)                  │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             │ JWT Bearer Token
                             │
┌────────────────────────────▼────────────────────────────────────┐
│                    DJANGO BACKEND API                            │
│                   http://localhost:8000                          │
│                                                                  │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │              AUTHENTICATION LAYER                        │   │
│  │  • JWT Token Validation                                  │   │
│  │  • User Registration & Login                             │   │
│  │  • Role-Based Access Control                             │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                  │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │                 API ENDPOINTS                            │   │
│  │  • POST /api/auth/register/                              │   │
│  │  • POST /api/auth/login/                                 │   │
│  │  • GET  /api/analyze/<token>/                            │   │
│  │  • POST /api/mark-scam/                                  │   │
│  │  • GET  /api/history/                                    │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                  │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │           INTELLIGENCE ENGINE ORCHESTRATOR               │   │
│  │                                                           │   │
│  │  ┌──────────────────────────────────────────────────┐   │   │
│  │  │  1. INGESTION SERVICE                            │   │   │
│  │  │     • Fetch from DexScreener API                 │   │   │
│  │  │     • Redis Cache (10 min TTL)                   │   │   │
│  │  └──────────────────────────────────────────────────┘   │   │
│  │                          │                               │   │
│  │  ┌──────────────────────▼──────────────────────────┐   │   │
│  │  │  2. FEATURE ENGINEERING                          │   │   │
│  │  │     • age_hours                                  │   │   │
│  │  │     • liquidity_ratio                            │   │   │
│  │  │     • volume_liquidity_ratio                     │   │   │
│  │  │     • Boolean flags                              │   │   │
│  │  └──────────────────────────────────────────────────┘   │   │
│  │                          │                               │   │
│  │         ┌────────────────┼────────────────┐             │   │
│  │         │                │                │             │   │
│  │  ┌──────▼──────┐  ┌─────▼──────┐  ┌─────▼──────┐      │   │
│  │  │ 3. GRAPH    │  │ 4. ML      │  │ 5. RAG     │      │   │
│  │  │    ENGINE   │  │    MODEL   │  │    ENGINE  │      │   │
│  │  │             │  │            │  │            │      │   │
│  │  │ • NetworkX  │  │ • Isolation│  │ • ChromaDB │      │   │
│  │  │ • Wallet    │  │   Forest   │  │ • Sentence │      │   │
│  │  │   Clustering│  │ • Anomaly  │  │   Transform│      │   │
│  │  │ • Centrality│  │   Detection│  │ • Similar  │      │   │
│  │  │             │  │            │  │   Scams    │      │   │
│  │  │ graph_score │  │  ml_score  │  │ rag_score  │      │   │
│  │  └──────┬──────┘  └─────┬──────┘  └─────┬──────┘      │   │
│  │         │                │                │             │   │
│  │         └────────────────┼────────────────┘             │   │
│  │                          │                               │   │
│  │  ┌──────────────────────▼──────────────────────────┐   │   │
│  │  │  6. FUSION ENGINE                                │   │   │
│  │  │     • Weighted Average                           │   │   │
│  │  │     • 35% ML + 30% Graph + 35% RAG               │   │   │
│  │  │     • Risk Level Classification                  │   │   │
│  │  │     final_score, risk_level                      │   │   │
│  │  └──────────────────────┬──────────────────────────┘   │   │
│  │                          │                               │   │
│  │  ┌──────────────────────▼──────────────────────────┐   │   │
│  │  │  7. GROQ LLM CLIENT                              │   │   │
│  │  │     • Model: llama3-8b-8192                      │   │   │
│  │  │     • Generate Explanation                       │   │   │
│  │  └──────────────────────┬──────────────────────────┘   │   │
│  │                          │                               │   │
│  │  ┌──────────────────────▼──────────────────────────┐   │   │
│  │  │  8. EXPLANATION SERVICE                          │   │   │
│  │  │     • Format Response                            │   │   │
│  │  │     • Include Similar Scams                      │   │   │
│  │  └──────────────────────────────────────────────────┘   │   │
│  └─────────────────────────────────────────────────────────┘   │
└────────────────────────────┬────────────────────────────────────┘
                             │
                ┌────────────┼────────────┐
                │            │            │
        ┌───────▼──────┐ ┌──▼──────┐ ┌──▼──────────┐
        │  PostgreSQL  │ │  Redis  │ │  External   │
        │   Database   │ │  Cache  │ │    APIs     │
        │              │ │         │ │             │
        │ • Users      │ │ • Token │ │ • DexScreen │
        │ • Analyses   │ │   Data  │ │ • Groq LLM  │
        │ • ScamFlags  │ │         │ │             │
        └──────────────┘ └─────────┘ └─────────────┘
```

## Data Flow Diagram

```
┌──────────┐
│  User    │
│  Input   │
│ (Token   │
│ Address) │
└────┬─────┘
     │
     ▼
┌─────────────────────────────────────────────────────────────┐
│                    ANALYSIS PIPELINE                         │
│                                                              │
│  Step 1: INGESTION                                          │
│  ┌────────────────────────────────────────────────────┐    │
│  │ • Check Redis Cache                                 │    │
│  │ • If miss: Fetch from DexScreener API              │    │
│  │ • Store in cache (10 min TTL)                      │    │
│  │ Output: token_data                                  │    │
│  └────────────────────────────────────────────────────┘    │
│                          │                                   │
│  Step 2: FEATURE ENGINEERING                                │
│  ┌────────────────────────────────────────────────────┐    │
│  │ • Calculate age_hours                               │    │
│  │ • Calculate liquidity_ratio                         │    │
│  │ • Calculate volume_liquidity_ratio                  │    │
│  │ • Set boolean flags                                 │    │
│  │ Output: features                                    │    │
│  └────────────────────────────────────────────────────┘    │
│                          │                                   │
│  Step 3: PARALLEL ANALYSIS                                  │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │   GRAPH      │  │     ML       │  │     RAG      │     │
│  │  ANALYSIS    │  │  PREDICTION  │  │  RETRIEVAL   │     │
│  │              │  │              │  │              │     │
│  │ Input:       │  │ Input:       │  │ Input:       │     │
│  │ • token_data │  │ • features   │  │ • token_data │     │
│  │              │  │              │  │ • features   │     │
│  │ Process:     │  │ Process:     │  │ Process:     │     │
│  │ • Build      │  │ • Load model │  │ • Embed      │     │
│  │   graph      │  │ • Predict    │  │   query      │     │
│  │ • Analyze    │  │ • Normalize  │  │ • Search DB  │     │
│  │   clusters   │  │              │  │ • Rank       │     │
│  │              │  │              │  │              │     │
│  │ Output:      │  │ Output:      │  │ Output:      │     │
│  │ graph_score  │  │ ml_score     │  │ rag_score    │     │
│  │              │  │              │  │ similar_scams│     │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘     │
│         │                 │                 │              │
│         └─────────────────┼─────────────────┘              │
│                           │                                 │
│  Step 4: FUSION                                             │
│  ┌────────────────────────────────────────────────────┐    │
│  │ • Weighted average:                                 │    │
│  │   final = 0.35*ml + 0.30*graph + 0.35*rag         │    │
│  │ • Classify risk level                              │    │
│  │ Output: final_score, risk_level                    │    │
│  └────────────────────────────────────────────────────┘    │
│                          │                                   │
│  Step 5: EXPLANATION                                        │
│  ┌────────────────────────────────────────────────────┐    │
│  │ • Build prompt with all data                       │    │
│  │ • Call Groq LLM                                    │    │
│  │ • Format response                                  │    │
│  │ Output: explanation                                │    │
│  └────────────────────────────────────────────────────┘    │
│                          │                                   │
│  Step 6: PERSISTENCE                                        │
│  ┌────────────────────────────────────────────────────┐    │
│  │ • Save to PostgreSQL                               │    │
│  │ • Link to user                                     │    │
│  │ • Timestamp                                        │    │
│  └────────────────────────────────────────────────────┘    │
│                          │                                   │
└──────────────────────────┼───────────────────────────────────┘
                           │
                           ▼
                    ┌──────────────┐
                    │   JSON       │
                    │  Response    │
                    │  to Client   │
                    └──────────────┘
```

## Component Interaction Matrix

```
┌─────────────────┬──────────┬──────────┬──────────┬──────────┬──────────┐
│                 │PostgreSQL│  Redis   │DexScreen │  Groq    │ ChromaDB │
├─────────────────┼──────────┼──────────┼──────────┼──────────┼──────────┤
│ Ingestion       │    -     │   R/W    │    R     │    -     │    -     │
│ Features        │    -     │    -     │    -     │    -     │    -     │
│ Graph Engine    │    -     │    -     │    -     │    -     │    -     │
│ ML Model        │    -     │    -     │    -     │    -     │    -     │
│ RAG Engine      │    -     │    -     │    -     │    -     │   R/W    │
│ Fusion          │    -     │    -     │    -     │    -     │    -     │
│ Groq Client     │    -     │    -     │    -     │    R     │    -     │
│ Explanation     │    -     │    -     │    -     │    -     │    -     │
│ Analysis Views  │   R/W    │    -     │    -     │    -     │    -     │
│ Auth Views      │   R/W    │    -     │    -     │    -     │    -     │
└─────────────────┴──────────┴──────────┴──────────┴──────────┴──────────┘

Legend: R = Read, W = Write
```

## Technology Stack

```
┌─────────────────────────────────────────────────────────────┐
│                        FRONTEND                              │
│  • React 18.2                                               │
│  • React Router 6.20                                        │
│  • Axios 1.6                                                │
│  • Recharts 2.10                                            │
└─────────────────────────────────────────────────────────────┘
                             │
                             │ REST API
                             │
┌─────────────────────────────────────────────────────────────┐
│                        BACKEND                               │
│  • Django 4.2                                               │
│  • Django REST Framework 3.14                               │
│  • SimpleJWT 5.3                                            │
│  • Django CORS Headers 4.3                                  │
└─────────────────────────────────────────────────────────────┘
                             │
                ┌────────────┼────────────┐
                │            │            │
┌───────────────▼──┐  ┌──────▼──────┐  ┌─▼──────────────┐
│   DATABASES      │  │  AI/ML      │  │  EXTERNAL      │
│                  │  │             │  │                │
│ • PostgreSQL 15  │  │ • scikit-   │  │ • DexScreener  │
│ • Redis 7        │  │   learn     │  │   API          │
│ • ChromaDB 0.4   │  │ • NetworkX  │  │ • Groq API     │
│                  │  │ • Sentence  │  │                │
│                  │  │   Transform │  │                │
└──────────────────┘  └─────────────┘  └────────────────┘
```

## Security Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     SECURITY LAYERS                          │
│                                                              │
│  Layer 1: TRANSPORT                                         │
│  ┌────────────────────────────────────────────────────┐    │
│  │ • HTTPS (Production)                                │    │
│  │ • CORS Configuration                                │    │
│  └────────────────────────────────────────────────────┘    │
│                                                              │
│  Layer 2: AUTHENTICATION                                    │
│  ┌────────────────────────────────────────────────────┐    │
│  │ • JWT Tokens (1 hour expiry)                       │    │
│  │ • Refresh Tokens (7 days)                          │    │
│  │ • Bearer Token in Headers                          │    │
│  └────────────────────────────────────────────────────┘    │
│                                                              │
│  Layer 3: AUTHORIZATION                                     │
│  ┌────────────────────────────────────────────────────┐    │
│  │ • IsAuthenticated Permission                       │    │
│  │ • Role-Based Access (user/analyst/admin)           │    │
│  └────────────────────────────────────────────────────┘    │
│                                                              │
│  Layer 4: DATA PROTECTION                                   │
│  ┌────────────────────────────────────────────────────┐    │
│  │ • Password Hashing (Django default)                │    │
│  │ • Environment Variables for Secrets                │    │
│  │ • SQL Injection Protection (ORM)                   │    │
│  └────────────────────────────────────────────────────┘    │
│                                                              │
│  Layer 5: RATE LIMITING                                     │
│  ┌────────────────────────────────────────────────────┐    │
│  │ • Anonymous: 100/hour                              │    │
│  │ • Authenticated: 1000/hour                         │    │
│  └────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────┘
```

## Deployment Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    DOCKER COMPOSE                            │
│                                                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │  PostgreSQL  │  │    Redis     │  │   Backend    │     │
│  │  Container   │  │  Container   │  │  Container   │     │
│  │              │  │              │  │              │     │
│  │  Port: 5432  │  │  Port: 6379  │  │  Port: 8000  │     │
│  │              │  │              │  │              │     │
│  │  Volume:     │  │              │  │  Volume:     │     │
│  │  postgres_   │  │              │  │  ./backend   │     │
│  │  data        │  │              │  │              │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
│                                                              │
│  ┌──────────────┐                                           │
│  │  Frontend    │                                           │
│  │  Container   │                                           │
│  │              │                                           │
│  │  Port: 3000  │                                           │
│  │              │                                           │
│  │  Volume:     │                                           │
│  │  ./frontend  │                                           │
│  └──────────────┘                                           │
│                                                              │
│  Network: bridge (default)                                  │
└─────────────────────────────────────────────────────────────┘
```

## Scalability Considerations

```
Current Architecture (MVP):
┌──────────┐     ┌──────────┐     ┌──────────┐
│ Frontend │────▶│ Backend  │────▶│ Database │
│ (Single) │     │ (Single) │     │ (Single) │
└──────────┘     └──────────┘     └──────────┘

Production Architecture (Scalable):
┌──────────┐     ┌──────────────────────────┐     ┌──────────┐
│   CDN    │     │    Load Balancer         │     │ Primary  │
│          │     │                          │     │ Database │
└──────────┘     └────────┬─────────────────┘     └────┬─────┘
                          │                             │
                ┌─────────┼─────────┐                  │
                │         │         │                  │
         ┌──────▼───┐ ┌──▼─────┐ ┌─▼────────┐        │
         │ Backend  │ │Backend │ │ Backend  │        │
         │ Instance │ │Instance│ │ Instance │        │
         │    1     │ │   2    │ │    3     │        │
         └──────────┘ └────────┘ └──────────┘        │
                          │                           │
                    ┌─────▼─────┐              ┌─────▼─────┐
                    │   Redis   │              │  Replica  │
                    │  Cluster  │              │ Database  │
                    └───────────┘              └───────────┘
```

---

This architecture provides:
- **Modularity**: Each component is independent
- **Scalability**: Stateless design allows horizontal scaling
- **Maintainability**: Clear separation of concerns
- **Security**: Multiple layers of protection
- **Performance**: Caching and optimized queries
- **Reliability**: Error handling and fallbacks
