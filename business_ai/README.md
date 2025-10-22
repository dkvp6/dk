# AI Business Analyst Module

## Overview

The AI Business Analyst is an intelligent analytics module for your Django travel booking platform that automatically generates insights and recommendations from your sales data.

## Features

✅ **Automated Analysis**: Analyzes booking data (daily, weekly, monthly)
✅ **AI-Powered Insights**: Uses GPT-4o-mini or rule-based fallback
✅ **Visual Dashboard**: Beautiful charts showing trends and performance
✅ **PDF Export**: Download professional reports
✅ **Mobile Responsive**: Works perfectly on all devices
✅ **Report History**: Track analysis over time

## Installation

The module is already installed and configured. To access it:

1. **Login** to your vendor or admin account
2. Navigate to the **AI Business Analyst** section from your dashboard
3. Or visit directly: `http://your-domain/ai-analyst/`

## Configuration

### OpenAI API (Optional)

For AI-powered insights using GPT-4o-mini:

1. Get an API key from [OpenAI](https://platform.openai.com/)
2. Create a `.env` file in the project root:
   ```bash
   OPENAI_API_KEY=your-api-key-here
   ```
3. Install python-dotenv:
   ```bash
   pip install python-dotenv
   ```
4. Load environment variables in `settings.py`:
   ```python
   from dotenv import load_dotenv
   load_dotenv()
   ```

**Note**: If no OpenAI API key is configured, the system automatically falls back to rule-based analysis (no API costs!).

## Usage

### Accessing the Dashboard

1. **From Vendor Dashboard**: Click "AI Business Analyst" in the sidebar
2. **From Admin Dashboard**: Click "View AI Analysis Dashboard" button
3. **Direct URL**: `/ai-analyst/`

### Features Explained

#### Period Selection
- **Daily**: Last 7 days of data
- **Weekly**: Last week's performance
- **Monthly**: Last 30 days analysis

#### Key Metrics
- Total Bookings
- Total Revenue
- Average Booking Value
- Active Packages

#### AI Insights
- Best-selling packages
- Low-performing packages
- Booking trends
- Revenue analysis
- Actionable recommendations

#### Charts
- **Daily Booking Trends**: Line chart showing bookings and revenue over time
- **Top Destinations**: Pie chart of popular destinations

#### Export Options
- **PDF Export**: Download a professional report
- **Report History**: View previous analyses

### Toggle AI Analysis

Use the toggle switch to choose between:
- **OpenAI Analysis**: Advanced AI-powered insights (requires API key)
- **Rule-Based Analysis**: Intelligent fallback system (free, no API needed)

## API Endpoints

- `/ai-analyst/` - Main dashboard
- `/ai-analyst/export-pdf/` - PDF export
- `/ai-analyst/api/analysis-data/` - JSON API for data
- `/ai-analyst/history/` - Report history

## Database Models

### AIAnalysisReport

Stores generated reports for historical tracking:

- `period_type`: daily, weekly, or monthly
- `period_start/end`: Date range of analysis
- `insights_json`: Full AI analysis data
- `summary`: Executive summary
- `recommendations`: List of suggestions
- `total_bookings/revenue`: Period statistics

## Customization

### Modifying Analysis Logic

Edit `/workspace/business_ai/ai_service.py` to customize:
- Analysis prompts
- Rule-based logic
- Insight generation

### Styling the Dashboard

Edit `/workspace/business_ai/templates/business_ai/ai_report.html` for:
- Custom colors and themes
- Additional charts
- Layout modifications

### Adding New Metrics

1. Update `_fetch_sales_data()` in `views.py`
2. Modify AI prompt in `ai_service.py`
3. Update template to display new metrics

## Troubleshooting

### "No bookings recorded"
- Ensure you have booking data in the database
- Check date range selection

### OpenAI errors
- Verify API key is correct
- Check API credits/quota
- System will automatically fallback to rule-based analysis

### Charts not displaying
- Ensure Chart.js CDN is accessible
- Check browser console for errors

## Cost Considerations

### With OpenAI (GPT-4o-mini)
- Very low cost: ~$0.01-0.02 per analysis
- Better insights and recommendations
- Natural language summaries

### Without OpenAI (Rule-based)
- **100% Free** - no API costs
- Intelligent pattern recognition
- Still provides valuable insights

## Security

- All views require authentication (`@login_required`)
- Only authenticated users can access reports
- Reports are user-specific (vendor sees only their data)

## Support

For issues or feature requests, contact your development team.

## Future Enhancements

- [ ] Email scheduled reports
- [ ] Predictive analytics
- [ ] Competitor analysis
- [ ] Customer segmentation
- [ ] Seasonal trend detection
- [ ] Integration with Google Analytics
