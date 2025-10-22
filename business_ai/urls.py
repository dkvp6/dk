from django.urls import path
from . import views

app_name = 'business_ai'

urlpatterns = [
    path('', views.ai_dashboard, name='ai_dashboard'),
    path('api/analysis/', views.ai_analysis_api, name='ai_analysis_api'),
    path('export/pdf/', views.export_pdf_report, name='export_pdf_report'),
    path('mobile/', views.mobile_dashboard, name='mobile_dashboard'),
]