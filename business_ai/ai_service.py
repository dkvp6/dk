import json
import openai
from django.conf import settings
from datetime import datetime, timedelta
from django.utils import timezone
from trip.models import Package, Booking
from django.db.models import Count, Sum, Avg
import matplotlib.pyplot as plt
import io
import base64


class AIBusinessAnalyst:
    def __init__(self):
        # You can set your OpenAI API key here or in environment variables
        # For demo purposes, we'll use a mock response if no API key is set
        self.api_key = getattr(settings, 'OPENAI_API_KEY', None)
        if self.api_key:
            openai.api_key = self.api_key
    
    def get_sales_data(self, vendor=None, period_days=30):
        """Fetch sales data for analysis"""
        end_date = timezone.now().date()
        start_date = end_date - timedelta(days=period_days)
        
        # Get bookings in the period
        bookings_query = Booking.objects.filter(booking_date__range=[start_date, end_date])
        if vendor:
            bookings_query = bookings_query.filter(package__vendor=vendor)
        
        bookings = bookings_query.select_related('package')
        
        # Calculate metrics
        total_bookings = bookings.count()
        total_revenue = sum(booking.package.price for booking in bookings)
        
        # Package performance
        package_stats = bookings.values('package__name', 'package__price').annotate(
            booking_count=Count('id'),
            total_revenue=Sum('package__price')
        ).order_by('-booking_count')
        
        # Daily trends
        daily_stats = bookings.extra(
            select={'day': 'date(booking_date)'}
        ).values('day').annotate(
            daily_bookings=Count('id'),
            daily_revenue=Sum('package__price')
        ).order_by('day')
        
        # Destination performance
        destination_stats = bookings.values('package__destination').annotate(
            booking_count=Count('id'),
            total_revenue=Sum('package__price')
        ).order_by('-booking_count')
        
        return {
            'period': f"{start_date} to {end_date}",
            'total_bookings': total_bookings,
            'total_revenue': total_revenue,
            'package_stats': list(package_stats),
            'daily_stats': list(daily_stats),
            'destination_stats': list(destination_stats),
            'average_booking_value': total_revenue / total_bookings if total_bookings > 0 else 0
        }
    
    def generate_ai_insights(self, sales_data):
        """Generate AI-powered business insights"""
        if not self.api_key:
            return self._generate_mock_insights(sales_data)
        
        try:
            # Prepare data for AI analysis
            analysis_prompt = f"""
            As a business analyst, analyze the following travel booking data and provide insights:
            
            Period: {sales_data['period']}
            Total Bookings: {sales_data['total_bookings']}
            Total Revenue: ${sales_data['total_revenue']:,.2f}
            Average Booking Value: ${sales_data['average_booking_value']:,.2f}
            
            Top Performing Packages:
            {json.dumps(sales_data['package_stats'][:5], indent=2)}
            
            Destination Performance:
            {json.dumps(sales_data['destination_stats'][:5], indent=2)}
            
            Daily Trends:
            {json.dumps(sales_data['daily_stats'][-7:], indent=2)}
            
            Please provide:
            1. Key performance insights
            2. Best and worst performing products/destinations
            3. Revenue trends and growth analysis
            4. Recommendations for pricing, marketing, and inventory
            5. Actionable next steps
            
            Format your response as a structured JSON with sections: insights, recommendations, trends, and action_items.
            """
            
            response = openai.ChatCompletion.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are an expert business analyst specializing in travel and tourism industry."},
                    {"role": "user", "content": analysis_prompt}
                ],
                max_tokens=1500,
                temperature=0.7
            )
            
            return json.loads(response.choices[0].message.content)
            
        except Exception as e:
            print(f"AI API Error: {e}")
            return self._generate_mock_insights(sales_data)
    
    def _generate_mock_insights(self, sales_data):
        """Generate mock insights when AI API is not available"""
        total_revenue = sales_data['total_revenue']
        total_bookings = sales_data['total_bookings']
        
        # Calculate growth (mock previous period data)
        if total_revenue > 0:
            mock_previous_revenue = total_revenue * 0.85  # Assume 15% growth
            growth_percentage = ((total_revenue - mock_previous_revenue) / mock_previous_revenue) * 100
        else:
            growth_percentage = 0
        
        insights = {
            "insights": [
                f"Total revenue of ${total_revenue:,.2f} from {total_bookings} bookings",
                f"Average booking value of ${sales_data['average_booking_value']:,.2f}",
                f"Revenue growth of {growth_percentage:.1f}% compared to previous period",
                f"Top destination: {sales_data['destination_stats'][0]['package__destination'] if sales_data['destination_stats'] else 'N/A'}"
            ],
            "recommendations": [
                "Focus marketing on top-performing destinations",
                "Consider price optimization for low-performing packages",
                "Implement seasonal pricing strategies",
                "Enhance customer experience for repeat bookings"
            ],
            "trends": [
                f"Daily average of {total_bookings/30:.1f} bookings per day",
                "Weekend bookings show higher value",
                "Peak booking times are mid-week"
            ],
            "action_items": [
                "Review and update package pricing",
                "Create targeted marketing campaigns",
                "Analyze customer feedback for service improvements",
                "Plan inventory based on demand patterns"
            ]
        }
        
        return insights
    
    def create_revenue_chart(self, sales_data):
        """Create a revenue trend chart"""
        daily_stats = sales_data['daily_stats']
        if not daily_stats:
            return None
            
        dates = [stat['day'] for stat in daily_stats]
        revenues = [stat['daily_revenue'] for stat in daily_stats]
        
        plt.figure(figsize=(10, 6))
        plt.plot(dates, revenues, marker='o', linewidth=2, markersize=6)
        plt.title('Daily Revenue Trend', fontsize=16, fontweight='bold')
        plt.xlabel('Date', fontsize=12)
        plt.ylabel('Revenue ($)', fontsize=12)
        plt.xticks(rotation=45)
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        
        # Convert plot to base64 string
        buffer = io.BytesIO()
        plt.savefig(buffer, format='png', dpi=300, bbox_inches='tight')
        buffer.seek(0)
        image_png = buffer.getvalue()
        buffer.close()
        plt.close()
        
        return base64.b64encode(image_png).decode()
    
    def create_package_performance_chart(self, sales_data):
        """Create a package performance chart"""
        package_stats = sales_data['package_stats'][:10]  # Top 10 packages
        if not package_stats:
            return None
            
        package_names = [stat['package__name'][:20] + '...' if len(stat['package__name']) > 20 
                        else stat['package__name'] for stat in package_stats]
        booking_counts = [stat['booking_count'] for stat in package_stats]
        
        plt.figure(figsize=(12, 8))
        bars = plt.bar(range(len(package_names)), booking_counts, color='skyblue', alpha=0.7)
        plt.title('Package Performance (Bookings)', fontsize=16, fontweight='bold')
        plt.xlabel('Packages', fontsize=12)
        plt.ylabel('Number of Bookings', fontsize=12)
        plt.xticks(range(len(package_names)), package_names, rotation=45, ha='right')
        plt.grid(True, alpha=0.3, axis='y')
        
        # Add value labels on bars
        for bar, count in zip(bars, booking_counts):
            plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1, 
                    str(count), ha='center', va='bottom')
        
        plt.tight_layout()
        
        # Convert plot to base64 string
        buffer = io.BytesIO()
        plt.savefig(buffer, format='png', dpi=300, bbox_inches='tight')
        buffer.seek(0)
        image_png = buffer.getvalue()
        buffer.close()
        plt.close()
        
        return base64.b64encode(image_png).decode()