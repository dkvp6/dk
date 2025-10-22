from __future__ import annotations
from typing import Any, Dict
from django.shortcuts import render
from django.http import HttpRequest, HttpResponse
from django.conf import settings
from .services.analytics import SalesAnalyticsService
from .services.ai_client import AIClient


def analyze_sales_view(request: HttpRequest) -> HttpResponse:
    service = SalesAnalyticsService()
    analytics = service.aggregate()

    payload = {
        'shop': getattr(settings, 'SHOP_NAME', 'Retail Shop'),
        'currency': getattr(settings, 'CURRENCY', 'USD'),
        'analytics': analytics,
    }

    ai = AIClient()
    insights = ai.analyze(payload)

    context: Dict[str, Any] = {
        'payload': payload,
        'insights': insights,
    }
    return render(request, 'business_ai/ai_report.html', context)


# Simple PDF export using xhtml2pdf
from django.template.loader import render_to_string
from io import BytesIO

def analyze_sales_pdf_view(request: HttpRequest) -> HttpResponse:
    # Import here to avoid import error if xhtml2pdf is not installed yet
    try:
        from xhtml2pdf import pisa  # type: ignore
    except Exception:
        return HttpResponse('PDF export requires xhtml2pdf. Please install it.', status=500)
    service = SalesAnalyticsService()
    analytics = service.aggregate()
    payload = {
        'shop': getattr(settings, 'SHOP_NAME', 'Retail Shop'),
        'currency': getattr(settings, 'CURRENCY', 'USD'),
        'analytics': analytics,
    }
    ai = AIClient()
    insights = ai.analyze(payload)

    html = render_to_string('business_ai/ai_report_pdf.html', {
        'payload': payload,
        'insights': insights,
    })
    result = BytesIO()
    pisa_status = pisa.CreatePDF(html, dest=result)
    if pisa_status.err:
        return HttpResponse('Error generating PDF', status=500)
    response = HttpResponse(result.getvalue(), content_type='application/pdf')
    response['Content-Disposition'] = 'inline; filename="ai_report.pdf"'
    return response
