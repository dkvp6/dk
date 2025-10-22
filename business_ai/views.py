from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, HttpResponse
from django.db.models import Sum, Count, Avg, Q
from django.utils import timezone
from datetime import timedelta, datetime
import json

from trip.models import Package, Booking
from .models import AIAnalysisReport
from .ai_service import get_ai_insights


@login_required
def ai_dashboard(request):
    """Main AI Business Analyst Dashboard"""
    
    # Get period from request (default to weekly)
    period_type = request.GET.get('period', 'weekly')
    
    # Calculate date range
    today = timezone.now().date()
    
    if period_type == 'daily':
        start_date = today - timedelta(days=1)
        period_days = 7  # Show last 7 days for daily view
    elif period_type == 'monthly':
        start_date = today - timedelta(days=30)
        period_days = 30
    else:  # weekly
        start_date = today - timedelta(days=7)
        period_days = 7
    
    # Fetch sales data
    sales_data = _fetch_sales_data(start_date, today, period_days)
    
    # Get AI insights
    use_openai = request.GET.get('use_ai', 'true').lower() == 'true'
    ai_insights = get_ai_insights(sales_data, use_openai=use_openai)
    
    # Save report to database
    _save_analysis_report(period_type, start_date, today, sales_data, ai_insights)
    
    context = {
        'period_type': period_type,
        'start_date': start_date,
        'end_date': today,
        'sales_data': sales_data,
        'ai_insights': ai_insights,
        'use_openai': use_openai,
    }
    
    return render(request, 'business_ai/ai_report.html', context)


@login_required
def get_analysis_data(request):
    """API endpoint to get analysis data as JSON"""
    period_type = request.GET.get('period', 'weekly')
    
    today = timezone.now().date()
    if period_type == 'daily':
        start_date = today - timedelta(days=7)
        period_days = 7
    elif period_type == 'monthly':
        start_date = today - timedelta(days=30)
        period_days = 30
    else:
        start_date = today - timedelta(days=7)
        period_days = 7
    
    sales_data = _fetch_sales_data(start_date, today, period_days)
    
    return JsonResponse(sales_data, safe=False)


@login_required
def export_pdf(request):
    """Export AI report as PDF"""
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
    from reportlab.lib.units import inch
    from io import BytesIO
    
    # Get latest report or generate new one
    period_type = request.GET.get('period', 'weekly')
    today = timezone.now().date()
    
    if period_type == 'daily':
        start_date = today - timedelta(days=7)
        period_days = 7
    elif period_type == 'monthly':
        start_date = today - timedelta(days=30)
        period_days = 30
    else:
        start_date = today - timedelta(days=7)
        period_days = 7
    
    sales_data = _fetch_sales_data(start_date, today, period_days)
    use_openai = request.GET.get('use_ai', 'true').lower() == 'true'
    ai_insights = get_ai_insights(sales_data, use_openai=use_openai)
    
    # Create PDF
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    story = []
    
    # Title
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#2C3E50'),
        spaceAfter=30,
    )
    story.append(Paragraph("AI Business Analysis Report", title_style))
    story.append(Spacer(1, 12))
    
    # Period info
    story.append(Paragraph(f"<b>Period:</b> {period_type.capitalize()}", styles['Normal']))
    story.append(Paragraph(f"<b>Date Range:</b> {start_date} to {today}", styles['Normal']))
    story.append(Spacer(1, 20))
    
    # Summary
    story.append(Paragraph("<b>Executive Summary</b>", styles['Heading2']))
    story.append(Paragraph(ai_insights.get('summary', 'No summary available'), styles['Normal']))
    story.append(Spacer(1, 20))
    
    # Key Statistics
    story.append(Paragraph("<b>Key Statistics</b>", styles['Heading2']))
    stats = sales_data.get('period_stats', {})
    stats_data = [
        ['Metric', 'Value'],
        ['Total Bookings', str(stats.get('total_bookings', 0))],
        ['Total Revenue', f"₹{stats.get('total_revenue', 0):,.2f}"],
        ['Average Booking Value', f"₹{stats.get('average_booking_value', 0):,.2f}"],
        ['Active Packages', str(stats.get('total_packages', 0))],
    ]
    
    stats_table = Table(stats_data, colWidths=[3*inch, 2*inch])
    stats_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    story.append(stats_table)
    story.append(Spacer(1, 20))
    
    # Insights
    story.append(Paragraph("<b>Key Insights</b>", styles['Heading2']))
    for insight in ai_insights.get('insights', []):
        story.append(Paragraph(f"• {insight}", styles['Normal']))
        story.append(Spacer(1, 6))
    story.append(Spacer(1, 20))
    
    # Recommendations
    story.append(Paragraph("<b>Recommendations</b>", styles['Heading2']))
    for rec in ai_insights.get('recommendations', []):
        story.append(Paragraph(f"• {rec}", styles['Normal']))
        story.append(Spacer(1, 6))
    
    # Build PDF
    doc.build(story)
    
    # Return response
    buffer.seek(0)
    response = HttpResponse(buffer.read(), content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="ai_report_{period_type}_{today}.pdf"'
    
    return response


def _fetch_sales_data(start_date, end_date, period_days):
    """Fetch and format sales data for AI analysis"""
    
    # Filter bookings in date range
    bookings = Booking.objects.filter(
        booking_date__gte=start_date,
        booking_date__lte=end_date
    ).select_related('package')
    
    # Overall statistics
    period_stats = bookings.aggregate(
        total_bookings=Count('id'),
        total_revenue=Sum('package__price'),
        average_booking_value=Avg('package__price')
    )
    
    # Handle None values
    period_stats['total_bookings'] = period_stats['total_bookings'] or 0
    period_stats['total_revenue'] = float(period_stats['total_revenue'] or 0)
    period_stats['average_booking_value'] = float(period_stats['average_booking_value'] or 0)
    period_stats['total_packages'] = Package.objects.filter(is_approved=True).count()
    
    # Top performing packages
    top_packages = bookings.values(
        'package__id', 'package__name', 'package__price', 'package__destination'
    ).annotate(
        bookings=Count('id'),
        revenue=Sum('package__price')
    ).order_by('-revenue')[:5]
    
    top_packages_list = [
        {
            'id': pkg['package__id'],
            'name': pkg['package__name'],
            'price': pkg['package__price'],
            'destination': pkg['package__destination'],
            'bookings': pkg['bookings'],
            'revenue': float(pkg['revenue'])
        }
        for pkg in top_packages
    ]
    
    # Low performing packages
    all_packages = Package.objects.filter(is_approved=True)
    booked_package_ids = bookings.values_list('package_id', flat=True).distinct()
    
    low_packages = all_packages.exclude(id__in=booked_package_ids)[:5]
    low_packages_list = [
        {
            'id': pkg.id,
            'name': pkg.name,
            'price': pkg.price,
            'destination': pkg.destination,
            'bookings': 0,
            'revenue': 0
        }
        for pkg in low_packages
    ]
    
    # Daily trends
    daily_trends = []
    for i in range(period_days):
        day = end_date - timedelta(days=period_days - i - 1)
        day_bookings = bookings.filter(booking_date=day)
        
        daily_stats = day_bookings.aggregate(
            bookings=Count('id'),
            revenue=Sum('package__price')
        )
        
        daily_trends.append({
            'date': day.strftime('%Y-%m-%d'),
            'bookings': daily_stats['bookings'] or 0,
            'revenue': float(daily_stats['revenue'] or 0)
        })
    
    # Package category analysis (by destination)
    destination_stats = bookings.values('package__destination').annotate(
        bookings=Count('id'),
        revenue=Sum('package__price')
    ).order_by('-bookings')
    
    destination_list = [
        {
            'destination': dest['package__destination'],
            'bookings': dest['bookings'],
            'revenue': float(dest['revenue'])
        }
        for dest in destination_stats
    ]
    
    return {
        'period_stats': period_stats,
        'top_packages': top_packages_list,
        'low_performing_packages': low_packages_list,
        'daily_trends': daily_trends,
        'destination_analysis': destination_list,
        'period_days': period_days,
    }


def _save_analysis_report(period_type, start_date, end_date, sales_data, ai_insights):
    """Save analysis report to database"""
    try:
        report = AIAnalysisReport.objects.create(
            period_type=period_type,
            period_start=start_date,
            period_end=end_date,
            insights_json=ai_insights,
            summary=ai_insights.get('summary', ''),
            recommendations='\n'.join(ai_insights.get('recommendations', [])),
            total_bookings=sales_data['period_stats']['total_bookings'],
            total_revenue=sales_data['period_stats']['total_revenue'],
            top_package=sales_data['top_packages'][0]['name'] if sales_data['top_packages'] else ''
        )
        return report
    except Exception as e:
        print(f"Error saving report: {e}")
        return None


@login_required
def report_history(request):
    """View previous AI analysis reports"""
    reports = AIAnalysisReport.objects.all()[:20]
    
    context = {
        'reports': reports
    }
    
    return render(request, 'business_ai/report_history.html', context)
