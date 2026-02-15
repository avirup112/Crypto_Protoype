from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

class TokenAnalysis(models.Model):
    RISK_LEVEL_CHOICES = (
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    )
    
    token_address = models.CharField(max_length=255, db_index=True)
    token_name = models.CharField(max_length=255, blank=True)
    token_symbol = models.CharField(max_length=50, blank=True)
    chain = models.CharField(max_length=50, blank=True)
    
    ml_score = models.FloatField()
    graph_score = models.FloatField()
    rag_score = models.FloatField()
    final_score = models.FloatField()
    risk_level = models.CharField(max_length=20, choices=RISK_LEVEL_CHOICES)
    
    features = models.JSONField()
    explanation = models.TextField()
    similar_scams = models.JSONField(default=list)
    
    analyzed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='analyses')
    analyzed_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'token_analyses'
        ordering = ['-analyzed_at']
        indexes = [
            models.Index(fields=['-analyzed_at']),
            models.Index(fields=['token_address']),
        ]
    
    def __str__(self):
        return f"{self.token_symbol or self.token_address} - {self.risk_level}"

class ScamFlag(models.Model):
    token_address = models.CharField(max_length=255, unique=True, db_index=True)
    token_name = models.CharField(max_length=255, blank=True)
    token_symbol = models.CharField(max_length=50, blank=True)
    
    reason = models.TextField()
    evidence = models.JSONField(default=dict)
    
    flagged_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='flagged_scams')
    flagged_at = models.DateTimeField(auto_now_add=True)
    verified = models.BooleanField(default=False)
    
    class Meta:
        db_table = 'scam_flags'
        ordering = ['-flagged_at']
    
    def __str__(self):
        return f"Scam: {self.token_symbol or self.token_address}"
