# Travel Booking Platform with AI Business Analyst

A comprehensive Django-based travel package booking system with integrated AI-powered business analytics.

## 🌟 Key Features

### Travel Booking System
- ✈️ Browse and book travel packages
- 🏢 Vendor management system
- 👤 User authentication and profiles
- 📦 Package creation and management
- 💳 Booking and payment integration
- 🎯 Package approval workflow

### 🤖 AI Business Analyst (NEW!)
- **Automated Analytics**: Daily, weekly, and monthly sales analysis
- **AI-Powered Insights**: Uses GPT-4o-mini or intelligent rule-based fallback
- **Visual Dashboard**: Beautiful charts and metrics
- **PDF Reports**: Export professional business reports
- **Mobile Responsive**: Works on all devices
- **Performance Tracking**: Identify best and low-performing packages
- **Actionable Recommendations**: Get specific suggestions to improve business

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- pip
- Virtual environment (recommended)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd travel
   ```

2. **Install dependencies**
   ```bash
   pip install Django django-widget-tweaks openai matplotlib plotly reportlab pillow requests
   ```

3. **Run migrations**
   ```bash
   python manage.py migrate
   ```

4. **Create a superuser**
   ```bash
   python manage.py createsuperuser
   ```

5. **Run the development server**
   ```bash
   python manage.py runserver
   ```

6. **Access the application**
   - Main site: http://localhost:8000/
   - Admin panel: http://localhost:8000/admin/
   - AI Dashboard: http://localhost:8000/ai-analyst/

## 🔧 Configuration

### AI Features Setup (Optional)

To enable AI-powered insights with GPT-4o-mini:

1. Get an OpenAI API key from https://platform.openai.com/
2. Create a `.env` file:
   ```bash
   cp .env.example .env
   ```
3. Add your API key to `.env`:
   ```
   OPENAI_API_KEY=your-api-key-here
   ```

**Note**: The system works perfectly without OpenAI - it automatically uses intelligent rule-based analysis!

## 📊 AI Business Analyst

### Access the Dashboard

**For Vendors:**
- Login to your vendor account
- Click "AI Business Analyst" in the sidebar

**For Admins:**
- Login to admin dashboard
- Click "View AI Analysis Dashboard"

### Features

#### Analysis Periods
- **Daily**: Last 7 days trend
- **Weekly**: Past week performance
- **Monthly**: Last 30 days comprehensive analysis

#### Metrics Tracked
- Total bookings
- Total revenue
- Average booking value
- Package performance
- Destination popularity
- Daily trends

#### AI Insights Include
- 📈 Best-selling packages analysis
- 📉 Low-performing package identification
- 💡 Revenue optimization suggestions
- 🎯 Pricing recommendations
- 📊 Trend analysis
- ✨ Growth opportunities

#### Export Options
- 📄 PDF reports for presentations
- 📜 Historical report tracking
- 📱 Mobile-friendly viewing

## 🏗️ Project Structure

```
travel/
├── business_ai/              # AI Business Analyst module
│   ├── templates/
│   │   └── business_ai/
│   │       ├── ai_report.html
│   │       └── report_history.html
│   ├── ai_service.py        # AI integration logic
│   ├── models.py            # Analysis report models
│   ├── views.py             # Dashboard views
│   └── urls.py              # URL routing
├── trip/                     # Main booking app
│   ├── models.py            # Package, Booking models
│   ├── views.py             # Booking views
│   └── templates/           # UI templates
├── travel/                   # Project settings
│   ├── settings.py
│   └── urls.py
└── manage.py
```

## 🔐 User Roles

1. **Customers**: Browse and book packages
2. **Vendors**: Create packages, view bookings, access AI insights
3. **Admins**: Approve packages, monitor system, access full analytics

## 📱 Screenshots & Features

### AI Dashboard Features
- Real-time booking analytics
- Interactive charts (Chart.js)
- Responsive design (Bootstrap 5)
- One-click PDF export
- Toggle between AI and rule-based analysis

## 🛠️ Technology Stack

- **Backend**: Django 5.2.1
- **Frontend**: Bootstrap 5, Chart.js
- **AI**: OpenAI GPT-4o-mini (optional)
- **Database**: SQLite (default) / PostgreSQL (production)
- **PDF**: ReportLab
- **Charts**: Chart.js, Matplotlib, Plotly

## 📈 API Endpoints

### AI Business Analyst
- `GET /ai-analyst/` - Main dashboard
- `GET /ai-analyst/export-pdf/` - Download PDF report
- `GET /ai-analyst/api/analysis-data/` - JSON data API
- `GET /ai-analyst/history/` - View report history

## 💰 Cost Considerations

### With OpenAI API
- GPT-4o-mini: ~$0.01-0.02 per analysis
- Better natural language insights
- More contextual recommendations

### Without OpenAI (Default)
- **100% Free** - No API costs
- Intelligent rule-based analysis
- Comprehensive insights still provided

## 🔒 Security Features

- User authentication required
- CSRF protection
- SQL injection prevention (Django ORM)
- Vendor data isolation
- Secure admin panel

## 📝 Development

### Adding New Features

1. Create new app: `python manage.py startapp app_name`
2. Add to `INSTALLED_APPS` in `settings.py`
3. Create models, views, templates
4. Register URLs

### Running Tests
```bash
python manage.py test
```

## 🐛 Troubleshooting

### AI Dashboard shows no data
- Ensure bookings exist in the database
- Check selected date range
- Verify user permissions

### OpenAI errors
- Verify API key in `.env`
- Check API quota/credits
- System auto-falls back to rule-based

### Charts not loading
- Clear browser cache
- Check internet connection (CDN)
- Verify Chart.js is loading

## 📄 License

This project is for educational purposes.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📧 Support

For issues, please create an issue in the repository or contact the development team.

## 🎯 Roadmap

- [ ] Email scheduled reports
- [ ] Predictive booking analytics
- [ ] Customer segmentation
- [ ] Multi-currency support
- [ ] Payment gateway integration
- [ ] Review and rating system
- [ ] Advanced AI recommendations

---

**Built with ❤️ using Django and AI**
