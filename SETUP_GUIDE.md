# AI Business Analyst - Setup Guide

## ✅ Installation Complete!

The AI Business Analyst module has been successfully installed and integrated into your Django travel booking platform.

## 🎯 Quick Access

### URLs
- **AI Dashboard**: http://localhost:8000/ai-analyst/
- **Report History**: http://localhost:8000/ai-analyst/history/
- **Admin Panel**: http://localhost:8000/admin/

### Test Credentials
A sample vendor account has been created:
- **Username**: `sample_vendor`
- **Password**: `password123`

## 📊 Sample Data

Sample data has been populated:
- ✅ 6 travel packages
- ✅ 53 bookings over the last 30 days
- ✅ Total revenue: ₹753,000

## 🚀 How to Use

### 1. Start the Server

```bash
cd /workspace
python3 manage.py runserver
```

### 2. Login

Navigate to: http://localhost:8000/

Login with:
- Sample vendor: `sample_vendor` / `password123`
- Or create your own admin: `python3 manage.py createsuperuser`

### 3. Access AI Dashboard

**Option A**: From Vendor Dashboard
- Login → Click "AI Business Analyst" in the sidebar

**Option B**: Direct URL
- Navigate to: http://localhost:8000/ai-analyst/

**Option C**: From Admin Dashboard
- Login as admin → Click "View AI Analysis Dashboard"

### 4. Explore Features

#### Analysis Periods
- Click **Daily**, **Weekly**, or **Monthly** to change the analysis period

#### AI Toggle
- Use the toggle switch to enable/disable OpenAI analysis
- Without API key: Uses intelligent rule-based analysis (free!)
- With API key: Uses GPT-4o-mini for advanced insights

#### Export
- Click **Export PDF** to download a professional report

#### Charts
- **Daily Booking Trends**: Shows bookings and revenue over time
- **Top Destinations**: Pie chart of popular destinations

## 🔑 OpenAI API Setup (Optional)

For AI-powered insights:

1. **Get API Key**
   - Visit: https://platform.openai.com/api-keys
   - Create a new API key

2. **Configure Environment**
   ```bash
   cd /workspace
   cp .env.example .env
   nano .env  # or use any text editor
   ```

3. **Add API Key**
   ```env
   OPENAI_API_KEY=sk-your-actual-api-key-here
   ```

4. **Install python-dotenv**
   ```bash
   pip install python-dotenv
   ```

5. **Update settings.py**
   Add at the top of `/workspace/travel/settings.py`:
   ```python
   from dotenv import load_dotenv
   load_dotenv()
   ```

6. **Restart Server**
   ```bash
   python3 manage.py runserver
   ```

7. **Test**
   - Go to AI dashboard
   - Toggle "Use OpenAI Analysis" ON
   - View enhanced AI insights!

## 📦 What's Installed

### New Django App: `business_ai`

```
business_ai/
├── models.py              # AIAnalysisReport model
├── views.py               # Dashboard, export, history views
├── ai_service.py          # AI integration (OpenAI + fallback)
├── urls.py                # URL routing
├── admin.py               # Admin interface
└── templates/
    └── business_ai/
        ├── ai_report.html        # Main dashboard
        └── report_history.html   # Historical reports
```

### Features Added

✅ **AI Analysis Engine**
- OpenAI GPT-4o-mini integration
- Intelligent rule-based fallback
- Automatic insight generation

✅ **Visual Dashboard**
- Bootstrap 5 responsive design
- Chart.js interactive charts
- Mobile-friendly interface

✅ **PDF Export**
- Professional report generation
- ReportLab integration
- Downloadable analytics

✅ **Database Models**
- AIAnalysisReport for history
- Automatic report saving

✅ **Navigation Integration**
- Added to vendor dashboard sidebar
- Added to admin dashboard
- Standalone access URL

## 🧪 Testing

### Test the Dashboard

1. **View Current Data**
   ```bash
   python3 manage.py runserver
   # Visit: http://localhost:8000/ai-analyst/
   ```

2. **Add More Bookings**
   - Create packages in admin panel
   - Add bookings manually or via forms

3. **Generate New Reports**
   - Change period (daily/weekly/monthly)
   - View different insights

### Test PDF Export

1. Go to AI dashboard
2. Click "Export PDF"
3. Check the downloaded report

### Test API Endpoint

```bash
curl http://localhost:8000/ai-analyst/api/analysis-data/?period=weekly
```

## 🎨 Customization

### Change Colors

Edit `/workspace/business_ai/templates/business_ai/ai_report.html`

Look for CSS variables:
```css
:root {
    --primary-color: #3498db;
    --success-color: #2ecc71;
    --warning-color: #f39c12;
    --danger-color: #e74c3c;
}
```

### Modify AI Prompts

Edit `/workspace/business_ai/ai_service.py`

Find the `_get_openai_insights()` function and modify the prompt.

### Add New Metrics

1. Update `_fetch_sales_data()` in `views.py`
2. Update template to display new metrics
3. Modify AI prompt to include new data

## 🔧 Troubleshooting

### Issue: "No module named 'business_ai'"
**Solution**: 
```bash
# Make sure business_ai is in INSTALLED_APPS
python3 manage.py check
python3 manage.py migrate
```

### Issue: Charts not displaying
**Solution**:
- Check browser console for errors
- Ensure internet connection (Chart.js CDN)
- Try different browser

### Issue: PDF export fails
**Solution**:
```bash
pip install reportlab
```

### Issue: OpenAI API errors
**Solution**:
- Check API key is correct
- Verify you have API credits
- System will auto-fallback to rule-based

### Issue: No data showing
**Solution**:
```bash
# Re-run sample data script
python3 populate_sample_data.py
```

## 📚 Documentation

- **Main README**: `/workspace/README.md`
- **AI Module README**: `/workspace/business_ai/README.md`
- **This Guide**: `/workspace/SETUP_GUIDE.md`

## 🎓 Next Steps

1. ✅ Test the dashboard with sample data
2. ⚙️ Configure OpenAI API (optional)
3. 📊 Add your real business data
4. 🎨 Customize colors and branding
5. 📱 Test on mobile devices
6. 📄 Generate and review PDF reports
7. 🚀 Deploy to production

## 💡 Tips

- Run weekly analyses to track trends
- Export PDFs for business meetings
- Use recommendations to optimize packages
- Monitor low-performing packages
- Track seasonal booking patterns

## 🆘 Support

If you encounter issues:

1. Check this guide's troubleshooting section
2. Review `/workspace/business_ai/README.md`
3. Check Django logs for errors
4. Verify all migrations are applied: `python3 manage.py migrate`

## 🎉 Success!

Your AI Business Analyst is now ready to help you make data-driven decisions!

Access it at: **http://localhost:8000/ai-analyst/**

---

**Happy Analyzing! 📊✨**
