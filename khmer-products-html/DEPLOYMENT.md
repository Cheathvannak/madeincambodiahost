# Khmer Products - Deployment Guide

## 🚀 Quick Start

Your project is now ready for deployment! Here's everything you need to know:

## 📋 What's Included

✅ **requirements.txt** - All Python dependencies including Gunicorn  
✅ **Procfile** - Configuration for deployment platforms  
✅ **deploy.sh** - Interactive deployment helper script  
✅ **Gunicorn** - Production-ready WSGI server  

## 🏠 Local Development

### Option 1: Using the deployment script
```bash
./deploy.sh
# Choose option 1 for development server
```

### Option 2: Manual setup
```bash
# Install dependencies
pip3 install -r requirements.txt

# Run development server
python3 api_server.py
```

## 🏭 Local Production Testing

```bash
# Using deployment script
./deploy.sh
# Choose option 2 for Gunicorn server

# Or manually:
gunicorn --bind 127.0.0.1:8000 api_server:app
```

## 🌐 Production Deployment

### Heroku
```bash
# Install Heroku CLI, then:
heroku create your-app-name
git add .
git commit -m "Deploy to Heroku"
git push heroku main
```

### Railway
1. Connect your GitHub repository to Railway
2. Railway will automatically detect and use your `Procfile`
3. Your app will be deployed automatically

### Render
1. Create a new Web Service
2. Connect your GitHub repository
3. Build Command: `pip install -r requirements.txt`
4. Start Command: `gunicorn api_server:app`

### DigitalOcean App Platform
1. Create a new App
2. Connect your GitHub repository
3. DigitalOcean will use your `Procfile` automatically

## 📱 Frontend Deployment

Your HTML/CSS/JS files can be deployed to:
- **Netlify** (drag & drop your files)
- **Vercel** (connect GitHub repository)
- **GitHub Pages** (enable in repository settings)
- **Any static hosting service**

## ⚙️ Important Configuration

### Update API URLs
After deploying your backend, update the API URLs in your JavaScript files:

```javascript
// Replace localhost URLs with your deployed API URL
const API_BASE_URL = 'https://your-app-name.herokuapp.com';
```

### CORS Configuration
The Flask app already includes CORS support for all origins. For production, consider restricting to your frontend domain:

```python
# In api_server.py
CORS(app, origins=['https://your-frontend-domain.com'])
```

### Database
- For development: SQLite file (`khmer_products.db`)
- For production: Consider PostgreSQL, MySQL, or cloud databases

## 🔧 Troubleshooting

### Common Issues
1. **Port binding**: Heroku assigns ports automatically via `$PORT` environment variable
2. **Database path**: Ensure `khmer_products.db` is in the same directory
3. **Dependencies**: Run `pip freeze > requirements.txt` to capture all dependencies

### Testing Deployment
```bash
# Test that all dependencies install correctly
pip3 install -r requirements.txt

# Test that Gunicorn can serve the app
gunicorn --check-config api_server:app

# Test API endpoints
curl http://localhost:8000/api/health
```

## 📞 Support

If you encounter issues:
1. Check the deployment script output
2. Verify all files are committed to Git
3. Ensure your database file exists
4. Check platform-specific logs

---

**Your Khmer Products website is ready for the world! 🌍**