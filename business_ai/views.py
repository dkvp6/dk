import json
from datetime import timedelta

from django.db.models import Count, Sum, F
from django.db.models.functions import TruncDay, TruncWeek, TruncMonth
from django.http import HttpResponse
from django.template.loader import render_to_string
from django.utils import timezone
from django.shortcuts import render

from xhtml2pdf import pisa

from trip.models import Booking, Package
from .ai_client import get_ai_insights


def _apply_scope(queryset, request):
    """Scope data to the current vendor if applicable (scope=mine)."""
    scope = request.GET.get("scope")
    user = getattr(request, "user", None)
    if scope == "mine" and user and user.is_authenticated and hasattr(user, "vendorprofile"):
        return queryset.filter(package__vendor=user)
    return queryset


def _aggregate_sales(request):
    """Return sales aggregates for daily/weekly/monthly and product rankings."""
    today = timezone.now().date()
    start_30 = today - timedelta(days=29)
    start_7 = today - timedelta(days=6)
    prev_30_start = today - timedelta(days=59)
    prev_30_end = today - timedelta(days=30)
    prev_7_start = today - timedelta(days=13)
    prev_7_end = today - timedelta(days=7)

    # Base queryset
    qs = Booking.objects.all()
    qs = _apply_scope(qs, request)

    # Daily - last 30 days
    daily_qs = (
        qs.filter(booking_date__gte=start_30)
        .annotate(day=TruncDay("booking_date"))
        .values("day")
        .annotate(
            count=Count("id"),
            revenue=Sum(F("package__price")),
        )
        .order_by("day")
    )
    daily = [
        {"date": d["day"].strftime("%Y-%m-%d"), "count": d["count"], "revenue": float(d["revenue"] or 0)}
        for d in daily_qs
    ]

    # Weekly - last 12 weeks
    start_12w = today - timedelta(weeks=11)
    weekly_qs = (
        qs.filter(booking_date__gte=start_12w)
        .annotate(week=TruncWeek("booking_date"))
        .values("week")
        .annotate(
            count=Count("id"),
            revenue=Sum(F("package__price")),
        )
        .order_by("week")
    )
    weekly = [
        {"week": d["week"].strftime("%Y-%m-%d"), "count": d["count"], "revenue": float(d["revenue"] or 0)}
        for d in weekly_qs
    ]

    # Monthly - last 12 months
    start_12m = today.replace(day=1) - timedelta(days=365)
    monthly_qs = (
        qs.filter(booking_date__gte=start_12m)
        .annotate(month=TruncMonth("booking_date"))
        .values("month")
        .annotate(
            count=Count("id"),
            revenue=Sum(F("package__price")),
        )
        .order_by("month")
    )
    monthly = [
        {"month": d["month"].strftime("%Y-%m"), "count": d["count"], "revenue": float(d["revenue"] or 0)}
        for d in monthly_qs
    ]

    # Best and low sellers (by bookings) - last 30 days
    ranked_qs = (
        qs.filter(booking_date__gte=start_30)
        .values("package__name")
        .annotate(
            count=Count("id"),
            revenue=Sum(F("package__price")),
        )
        .order_by("-count", "-revenue")
    )
    best_sellers = [
        {"name": r["package__name"], "count": r["count"], "revenue": float(r["revenue"] or 0)}
        for r in ranked_qs[:5]
    ]
    low_sellers = [
        {"name": r["package__name"], "count": r["count"], "revenue": float(r["revenue"] or 0)}
        for r in ranked_qs.order_by("count", "revenue")[:5]
    ]

    # Growth metrics
    cur_30_rev = (
        qs.filter(booking_date__gte=start_30).aggregate(rev=Sum(F("package__price"))).get("rev") or 0
    )
    prev_30_rev = (
        qs.filter(booking_date__gte=prev_30_start, booking_date__lte=prev_30_end)
        .aggregate(rev=Sum(F("package__price")))
        .get("rev")
        or 0
    )
    cur_7_rev = (
        qs.filter(booking_date__gte=start_7).aggregate(rev=Sum(F("package__price"))).get("rev") or 0
    )
    prev_7_rev = (
        qs.filter(booking_date__gte=prev_7_start, booking_date__lte=prev_7_end)
        .aggregate(rev=Sum(F("package__price")))
        .get("rev")
        or 0
    )

    def pct(cur, prev):
        if not prev:
            return 100.0 if cur > 0 else 0.0
        return ((cur - prev) / prev) * 100.0

    growth = {
        "d30_vs_prev_d30": float(pct(cur_30_rev, prev_30_rev)),
        "d7_vs_prev_d7": float(pct(cur_7_rev, prev_7_rev)),
        # For monthly trend, approximate from last 3 months vs prior 3 months
    }

    # Build payload for AI
    sales_payload = {
        "currency": "USD",
        "daily": daily,
        "weekly": weekly,
        "monthly": monthly,
        "best_sellers": best_sellers,
        "low_sellers": low_sellers,
        "growth": growth,
        "meta": {
            "generated_at": timezone.now().isoformat(),
            "scope": "mine" if request.GET.get("scope") == "mine" else "all",
        },
    }
    return sales_payload


def analyze_sales_view(request):
    sales_payload = _aggregate_sales(request)
    insights = get_ai_insights(sales_payload)

    context = {
        "sales_payload_json": json.dumps(sales_payload),
        "insights": insights,
    }
    return render(request, "business_ai/ai_report.html", context)


def ai_report_pdf(request):
    sales_payload = _aggregate_sales(request)
    insights = get_ai_insights(sales_payload)

    context = {
        "sales_payload_json": json.dumps(sales_payload),
        "insights": insights,
        "pdf_mode": True,
    }

    html = render_to_string("business_ai/ai_report.html", context)
    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = "attachment; filename=ai_report.pdf"
    pisa.CreatePDF(src=html, dest=response)  # type: ignore
    return response
