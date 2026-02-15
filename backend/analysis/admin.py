from django.contrib import admin
from .models import TokenAnalysis, ScamFlag

@admin.register(TokenAnalysis)
class TokenAnalysisAdmin(admin.ModelAdmin):
    list_display = ('token_symbol', 'token_address', 'risk_level', 'final_score', 'analyzed_at')
    list_filter = ('risk_level', 'analyzed_at', 'chain')
    search_fields = ('token_address', 'token_name', 'token_symbol')
    readonly_fields = ('analyzed_at',)

@admin.register(ScamFlag)
class ScamFlagAdmin(admin.ModelAdmin):
    list_display = ('token_symbol', 'token_address', 'verified', 'flagged_at')
    list_filter = ('verified', 'flagged_at')
    search_fields = ('token_address', 'token_name', 'token_symbol')
    readonly_fields = ('flagged_at',)
