from rest_framework import serializers
from .models import TokenAnalysis, ScamFlag

class TokenAnalysisSerializer(serializers.ModelSerializer):
    analyzed_by_username = serializers.CharField(source='analyzed_by.username', read_only=True)
    
    class Meta:
        model = TokenAnalysis
        fields = (
            'id', 'token_address', 'token_name', 'token_symbol', 'chain',
            'ml_score', 'graph_score', 'rag_score', 'final_score', 'risk_level',
            'features', 'explanation', 'similar_scams',
            'analyzed_by', 'analyzed_by_username', 'analyzed_at'
        )
        read_only_fields = ('id', 'analyzed_at', 'analyzed_by')

class ScamFlagSerializer(serializers.ModelSerializer):
    flagged_by_username = serializers.CharField(source='flagged_by.username', read_only=True)
    
    class Meta:
        model = ScamFlag
        fields = (
            'id', 'token_address', 'token_name', 'token_symbol',
            'reason', 'evidence', 'flagged_by', 'flagged_by_username',
            'flagged_at', 'verified'
        )
        read_only_fields = ('id', 'flagged_at', 'flagged_by')

class AnalyzeRequestSerializer(serializers.Serializer):
    token_address = serializers.CharField(max_length=255)
