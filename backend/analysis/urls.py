from django.urls import path
from .views import (
    AnalyzeTokenView,
    MarkScamView,
    AnalysisHistoryView,
    ScamFlagsView,
    TokenAnalysisDetailView
)

urlpatterns = [
    path('analyze/<str:token_address>/', AnalyzeTokenView.as_view(), name='analyze_token'),
    path('mark-scam/', MarkScamView.as_view(), name='mark_scam'),
    path('history/', AnalysisHistoryView.as_view(), name='analysis_history'),
    path('scam-flags/', ScamFlagsView.as_view(), name='scam_flags'),
    path('detail/<int:pk>/', TokenAnalysisDetailView.as_view(), name='analysis_detail'),
]
