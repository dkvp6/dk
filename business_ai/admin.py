from django.contrib import admin
from .models import AIAnalysisReport


class AIAnalysisReportAdmin(admin.ModelAdmin):
    list_display = ['period_type', 'period_start', 'period_end', 'total_bookings', 'total_revenue', 'created_at']
    list_filter = ['period_type', 'created_at']
    search_fields = ['summary', 'recommendations']
    readonly_fields = ['created_at']
    
    fieldsets = (
        ('Period Information', {
            'fields': ('period_type', 'period_start', 'period_end', 'created_at')
        }),
        ('Statistics', {
            'fields': ('total_bookings', 'total_revenue', 'top_package')
        }),
        ('AI Analysis', {
            'fields': ('summary', 'recommendations', 'insights_json')
        }),
    )


admin.site.register(AIAnalysisReport, AIAnalysisReportAdmin)
