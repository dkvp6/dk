from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse, HttpResponse
from django.utils import timezone
from datetime import datetime, timedelta
from .ai_service import AIBusinessAnalyst
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from io import BytesIO


@login_required
def ai_dashboard(request):
    """Main AI Business Analyst dashboard"""
    try:
        analyst = AIBusinessAnalyst()
        
        # Get period from request (default to 30 days)
        period_days = int(request.GET.get('period', 30))
        
        # Check if user is a vendor
        vendor = request.user if hasattr(request.user, 'vendorprofile') else None
        
        # Get sales data
        sales_data = analyst.get_sales_data(vendor=vendor, period_days=period_days)
        
        # Generate AI insights
        ai_insights = analyst.generate_ai_insights(sales_data)
        
        # Create charts
        revenue_chart = analyst.create_revenue_chart(sales_data)
        package_chart = analyst.create_package_performance_chart(sales_data)
        
        context = {
            'sales_data': sales_data,
            'ai_insights': ai_insights,
            'revenue_chart': revenue_chart,
            'package_chart': package_chart,
            'period_days': period_days,
            'is_vendor': vendor is not None,
        }
        
        return render(request, 'business_ai/ai_dashboard.html', context)
        
    except Exception as e:
        messages.error(request, f"Error generating AI analysis: {str(e)}")
        return render(request, 'business_ai/ai_dashboard.html', {
            'error': str(e),
            'is_vendor': hasattr(request.user, 'vendorprofile')
        })


@login_required
def ai_analysis_api(request):
    """API endpoint for AJAX analysis updates"""
    try:
        analyst = AIBusinessAnalyst()
        period_days = int(request.GET.get('period', 30))
        vendor = request.user if hasattr(request.user, 'vendorprofile') else None
        
        sales_data = analyst.get_sales_data(vendor=vendor, period_days=period_days)
        ai_insights = analyst.generate_ai_insights(sales_data)
        
        return JsonResponse({
            'success': True,
            'sales_data': sales_data,
            'ai_insights': ai_insights
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        })


@login_required
def export_pdf_report(request):
    """Export AI analysis report as PDF"""
    try:
        analyst = AIBusinessAnalyst()
        period_days = int(request.GET.get('period', 30))
        vendor = request.user if hasattr(request.user, 'vendorprofile') else None
        
        sales_data = analyst.get_sales_data(vendor=vendor, period_days=period_days)
        ai_insights = analyst.generate_ai_insights(sales_data)
        
        # Create PDF
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter)
        styles = getSampleStyleSheet()
        story = []
        
        # Title
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            alignment=1,  # Center alignment
        )
        story.append(Paragraph("AI Business Analysis Report", title_style))
        story.append(Spacer(1, 20))
        
        # Report period
        story.append(Paragraph(f"<b>Report Period:</b> {sales_data['period']}", styles['Normal']))
        story.append(Spacer(1, 10))
        
        # Key metrics
        story.append(Paragraph("<b>Key Metrics</b>", styles['Heading2']))
        metrics_data = [
            ['Metric', 'Value'],
            ['Total Bookings', str(sales_data['total_bookings'])],
            ['Total Revenue', f"${sales_data['total_revenue']:,.2f}"],
            ['Average Booking Value', f"${sales_data['average_booking_value']:,.2f}"],
        ]
        
        metrics_table = Table(metrics_data)
        metrics_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 14),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(metrics_table)
        story.append(Spacer(1, 20))
        
        # AI Insights
        story.append(Paragraph("<b>AI-Generated Insights</b>", styles['Heading2']))
        for insight in ai_insights.get('insights', []):
            story.append(Paragraph(f"• {insight}", styles['Normal']))
        story.append(Spacer(1, 15))
        
        # Recommendations
        story.append(Paragraph("<b>Recommendations</b>", styles['Heading2']))
        for rec in ai_insights.get('recommendations', []):
            story.append(Paragraph(f"• {rec}", styles['Normal']))
        story.append(Spacer(1, 15))
        
        # Action Items
        story.append(Paragraph("<b>Action Items</b>", styles['Heading2']))
        for action in ai_insights.get('action_items', []):
            story.append(Paragraph(f"• {action}", styles['Normal']))
        story.append(Spacer(1, 15))
        
        # Top Packages
        if sales_data['package_stats']:
            story.append(Paragraph("<b>Top Performing Packages</b>", styles['Heading2']))
            package_data = [['Package', 'Bookings', 'Revenue']]
            for pkg in sales_data['package_stats'][:5]:
                package_data.append([
                    pkg['package__name'][:30] + '...' if len(pkg['package__name']) > 30 else pkg['package__name'],
                    str(pkg['booking_count']),
                    f"${pkg['total_revenue']:,.2f}"
                ])
            
            package_table = Table(package_data)
            package_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            story.append(package_table)
        
        # Build PDF
        doc.build(story)
        buffer.seek(0)
        
        # Create response
        response = HttpResponse(buffer.getvalue(), content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="ai_business_report_{timezone.now().strftime("%Y%m%d_%H%M%S")}.pdf"'
        
        return response
        
    except Exception as e:
        messages.error(request, f"Error generating PDF: {str(e)}")
        return redirect('ai_dashboard')


@login_required
def mobile_dashboard(request):
    """Mobile-optimized dashboard view"""
    try:
        analyst = AIBusinessAnalyst()
        period_days = int(request.GET.get('period', 30))
        vendor = request.user if hasattr(request.user, 'vendorprofile') else None
        
        sales_data = analyst.get_sales_data(vendor=vendor, period_days=period_days)
        ai_insights = analyst.generate_ai_insights(sales_data)
        
        context = {
            'sales_data': sales_data,
            'ai_insights': ai_insights,
            'period_days': period_days,
            'is_vendor': vendor is not None,
            'is_mobile': True,
        }
        
        return render(request, 'business_ai/mobile_dashboard.html', context)
        
    except Exception as e:
        messages.error(request, f"Error generating mobile analysis: {str(e)}")
        return render(request, 'business_ai/mobile_dashboard.html', {
            'error': str(e),
            'is_vendor': hasattr(request.user, 'vendorprofile'),
            'is_mobile': True,
        })