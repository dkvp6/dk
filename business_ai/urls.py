from django.urls import path
from . import views

urlpatterns = [
    path('analyze/', views.analyze_sales_view, name='analyze_sales'),
    path('analyze/pdf/', views.analyze_sales_pdf_view, name='analyze_sales_pdf'),
]
