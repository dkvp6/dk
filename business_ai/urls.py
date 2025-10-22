from django.urls import path
from . import views

app_name = 'business_ai'

urlpatterns = [
    path('', views.ai_dashboard, name='ai_dashboard'),
    path('export-pdf/', views.export_pdf, name='export_pdf'),
    path('api/analysis-data/', views.get_analysis_data, name='analysis_data'),
    path('history/', views.report_history, name='report_history'),
]
