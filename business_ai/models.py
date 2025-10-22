from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class AIAnalysisReport(models.Model):
    """Store AI-generated analysis reports for future reference"""
    created_at = models.DateTimeField(auto_now_add=True)
    period_type = models.CharField(max_length=20, choices=[
        ('daily', 'Daily'),
        ('weekly', 'Weekly'),
        ('monthly', 'Monthly'),
    ])
    period_start = models.DateField()
    period_end = models.DateField()
    
    # AI generated insights
    insights_json = models.JSONField()
    summary = models.TextField()
    recommendations = models.TextField()
    
    # Statistics snapshot
    total_bookings = models.IntegerField(default=0)
    total_revenue = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    top_package = models.CharField(max_length=255, blank=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.period_type} Report - {self.created_at.strftime('%Y-%m-%d')}"
