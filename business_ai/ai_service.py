"""
AI Service Module for Business Analysis
Supports OpenAI GPT-4o-mini with fallback to rule-based analysis
"""

import json
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
import os


def get_ai_insights(sales_data: Dict[str, Any], use_openai: bool = True) -> Dict[str, Any]:
    """
    Generate AI insights from sales data
    
    Args:
        sales_data: Dictionary containing sales statistics
        use_openai: Whether to use OpenAI API (if False, uses rule-based analysis)
    
    Returns:
        Dictionary with insights, recommendations, and summary
    """
    
    # Try OpenAI first if enabled
    if use_openai:
        try:
            insights = _get_openai_insights(sales_data)
            if insights:
                return insights
        except Exception as e:
            print(f"OpenAI analysis failed: {e}")
            # Fall through to rule-based analysis
    
    # Fallback to rule-based analysis
    return _get_rule_based_insights(sales_data)


def _get_openai_insights(sales_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Get insights using OpenAI GPT-4o-mini"""
    try:
        from openai import OpenAI
        
        api_key = os.getenv('OPENAI_API_KEY')
        if not api_key:
            return None
        
        client = OpenAI(api_key=api_key)
        
        # Prepare the prompt
        prompt = f"""You are an expert business analyst for a travel booking platform. Analyze this sales data and provide actionable insights.

Sales Data:
{json.dumps(sales_data, indent=2)}

Please provide:
1. **Key Insights**: 3-5 most important findings about the business performance
2. **Top Performers**: Analysis of best-selling packages and why they're successful
3. **Areas of Concern**: Low-performing packages or concerning trends
4. **Revenue Analysis**: Trends in revenue and profitability
5. **Recommendations**: 3-5 specific, actionable recommendations for improving business performance

Format your response as JSON with these keys:
- insights: array of insight strings
- top_performers: object with analysis
- concerns: array of concern strings
- revenue_analysis: string
- recommendations: array of recommendation strings
- summary: brief overall summary (2-3 sentences)
"""

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are an expert business analyst specializing in travel and tourism industry analytics."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=1500
        )
        
        # Parse the AI response
        ai_response = response.choices[0].message.content.strip()
        
        # Try to extract JSON from the response
        if '```json' in ai_response:
            ai_response = ai_response.split('```json')[1].split('```')[0].strip()
        elif '```' in ai_response:
            ai_response = ai_response.split('```')[1].split('```')[0].strip()
        
        insights_data = json.loads(ai_response)
        return insights_data
        
    except Exception as e:
        print(f"OpenAI API error: {e}")
        return None


def _get_rule_based_insights(sales_data: Dict[str, Any]) -> Dict[str, Any]:
    """Generate insights using rule-based analysis (fallback)"""
    
    insights = []
    concerns = []
    recommendations = []
    
    # Extract data
    period_stats = sales_data.get('period_stats', {})
    total_bookings = period_stats.get('total_bookings', 0)
    total_revenue = period_stats.get('total_revenue', 0)
    avg_booking_value = period_stats.get('average_booking_value', 0)
    
    top_packages = sales_data.get('top_packages', [])
    low_packages = sales_data.get('low_performing_packages', [])
    daily_trends = sales_data.get('daily_trends', [])
    
    # Generate insights based on rules
    
    # Booking volume insight
    if total_bookings > 0:
        insights.append(f"Total of {total_bookings} bookings generated ₹{total_revenue:,.2f} in revenue during this period.")
    else:
        concerns.append("No bookings recorded in this period - immediate action required!")
        recommendations.append("Review package pricing and marketing strategies immediately.")
    
    # Average booking value
    if avg_booking_value > 0:
        insights.append(f"Average booking value is ₹{avg_booking_value:,.2f}.")
        if avg_booking_value < 5000:
            recommendations.append("Consider upselling premium packages to increase average booking value.")
        elif avg_booking_value > 15000:
            insights.append("Strong performance in premium package segment!")
    
    # Top packages analysis
    if top_packages:
        top_pkg = top_packages[0]
        insights.append(f"'{top_pkg['name']}' is the top performer with {top_pkg['bookings']} bookings and ₹{top_pkg['revenue']:,.2f} revenue.")
        
        if len(top_packages) >= 3:
            recommendations.append("Promote top 3 packages more aggressively to maximize revenue.")
    
    # Low performers
    if low_packages:
        concerns.append(f"{len(low_packages)} packages have low or zero bookings.")
        recommendations.append("Review pricing, description, and imagery for low-performing packages.")
        recommendations.append("Consider offering limited-time discounts on slow-moving packages.")
    
    # Trend analysis
    if len(daily_trends) >= 7:
        recent_bookings = sum(day['bookings'] for day in daily_trends[-3:])
        earlier_bookings = sum(day['bookings'] for day in daily_trends[:3])
        
        if recent_bookings > earlier_bookings * 1.2:
            insights.append("📈 Positive trend: Bookings are increasing over the period!")
        elif recent_bookings < earlier_bookings * 0.8:
            concerns.append("📉 Declining trend: Bookings are decreasing.")
            recommendations.append("Launch promotional campaign to boost bookings.")
    
    # General recommendations
    if not recommendations:
        recommendations.append("Maintain current strategies while monitoring performance metrics.")
        recommendations.append("Continue engaging with customers for feedback.")
    
    # Revenue recommendations
    if total_revenue > 0:
        if total_revenue < 50000:
            recommendations.append("Focus on customer acquisition through targeted marketing.")
        else:
            recommendations.append("Strong revenue! Consider expanding package offerings.")
    
    # Generate summary
    summary_parts = []
    if total_bookings > 0:
        summary_parts.append(f"Period shows {total_bookings} bookings with ₹{total_revenue:,.2f} revenue.")
    
    if top_packages:
        summary_parts.append(f"'{top_packages[0]['name']}' leads in performance.")
    
    if concerns:
        summary_parts.append(f"{len(concerns)} areas need attention.")
    else:
        summary_parts.append("Overall performance is healthy.")
    
    summary = " ".join(summary_parts)
    
    return {
        'insights': insights,
        'top_performers': {
            'analysis': f"Top {min(3, len(top_packages))} packages are driving majority of bookings." if top_packages else "No clear top performers identified.",
            'packages': top_packages[:3]
        },
        'concerns': concerns,
        'revenue_analysis': f"Total revenue of ₹{total_revenue:,.2f} from {total_bookings} bookings indicates {'healthy' if avg_booking_value > 7000 else 'moderate'} business performance.",
        'recommendations': recommendations,
        'summary': summary
    }


def format_recommendations_html(recommendations: list) -> str:
    """Format recommendations as HTML list"""
    if not recommendations:
        return "<p>No specific recommendations at this time.</p>"
    
    html = "<ul class='list-group'>"
    for rec in recommendations:
        html += f"<li class='list-group-item'><i class='fa fa-lightbulb-o text-warning'></i> {rec}</li>"
    html += "</ul>"
    return html
