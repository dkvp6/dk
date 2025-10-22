from django.urls import path
from .views import analyze_sales_view, ai_report_pdf

urlpatterns = [
    path("report/", analyze_sales_view, name="ai_report"),
    path("report/pdf/", ai_report_pdf, name="ai_report_pdf"),
]
