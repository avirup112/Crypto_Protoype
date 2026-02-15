from rest_framework import status, generics
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from .models import TokenAnalysis, ScamFlag
from .serializers import (
    TokenAnalysisSerializer, 
    ScamFlagSerializer,
    AnalyzeRequestSerializer
)
from .services.ingestion import fetch_token_data
from .services.features import engineer_features
from .services.graph_engine import analyze_wallet_graph
from .services.anomaly_model import predict_anomaly
from .services.rag_engine import retrieve_similar_scams
from .services.fusion import fuse_risk_scores
from .services.explain import generate_explanation
import logging

logger = logging.getLogger(__name__)

class AnalyzeTokenView(APIView):
    permission_classes = (IsAuthenticated,)
    
    def get(self, request, token_address):
        try:
            logger.info(f"Analysis request for token: {token_address} by user: {request.user.username}")
            
            token_data = fetch_token_data(token_address)
            if not token_data:
                return Response(
                    {'error': 'Unable to fetch token data. Token may not exist or API is unavailable.'},
                    status=status.HTTP_404_NOT_FOUND
                )
            
            features = engineer_features(token_data)
            if not features:
                return Response(
                    {'error': 'Failed to engineer features'},
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR
                )
            
            graph_metrics = analyze_wallet_graph(token_address, token_data)
            graph_score = graph_metrics.get('graph_risk_score', 0.5)
            
            ml_score = predict_anomaly(features)
            
            similar_scams, rag_score = retrieve_similar_scams(token_data, features)
            
            final_score, risk_level = fuse_risk_scores(ml_score, graph_score, rag_score)
            
            explanation = generate_explanation(
                token_data, features, ml_score, graph_score, 
                rag_score, final_score, risk_level, similar_scams
            )
            
            features.update(graph_metrics)
            
            analysis = TokenAnalysis.objects.create(
                token_address=token_address,
                token_name=token_data.get('name', ''),
                token_symbol=token_data.get('symbol', ''),
                chain=token_data.get('chain', ''),
                ml_score=ml_score,
                graph_score=graph_score,
                rag_score=rag_score,
                final_score=final_score,
                risk_level=risk_level,
                features=features,
                explanation=explanation,
                similar_scams=similar_scams,
                analyzed_by=request.user
            )
            
            serializer = TokenAnalysisSerializer(analysis)
            
            logger.info(f"Analysis completed for {token_address}: {risk_level} risk")
            
            return Response(serializer.data, status=status.HTTP_200_OK)
            
        except Exception as e:
            logger.error(f"Error analyzing token {token_address}: {str(e)}")
            return Response(
                {'error': f'Analysis failed: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

class MarkScamView(APIView):
    permission_classes = (IsAuthenticated,)
    
    def post(self, request):
        try:
            serializer = ScamFlagSerializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            
            scam_flag = serializer.save(flagged_by=request.user)
            
            logger.info(f"Token {scam_flag.token_address} flagged as scam by {request.user.username}")
            
            return Response(
                ScamFlagSerializer(scam_flag).data,
                status=status.HTTP_201_CREATED
            )
            
        except Exception as e:
            logger.error(f"Error marking scam: {str(e)}")
            return Response(
                {'error': f'Failed to mark as scam: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

class AnalysisHistoryView(generics.ListAPIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = TokenAnalysisSerializer
    
    def get_queryset(self):
        return TokenAnalysis.objects.filter(analyzed_by=self.request.user)

class ScamFlagsView(generics.ListAPIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = ScamFlagSerializer
    queryset = ScamFlag.objects.all()

class TokenAnalysisDetailView(generics.RetrieveAPIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = TokenAnalysisSerializer
    queryset = TokenAnalysis.objects.all()
