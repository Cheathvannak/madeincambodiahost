#!/bin/bash

# Khmer Products Deployment Script
# This script helps deploy the application locally and provides production deployment guidance

echo "🚀 Khmer Products Deployment Helper"
echo "==================================="

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3 first."
    exit 1
fi

# Check if pip is installed
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 is not installed. Please install pip3 first."
    exit 1
fi

echo "✅ Python 3 and pip3 are available"

# Install dependencies
echo "📦 Installing dependencies..."
pip3 install -r requirements.txt

if [ $? -eq 0 ]; then
    echo "✅ Dependencies installed successfully"
else
    echo "❌ Failed to install dependencies"
    exit 1
fi

# Check if database exists
if [ ! -f "khmer_products.db" ]; then
    echo "⚠️  Database not found. Creating database..."
    if [ -f "create_database.py" ]; then
        python3 create_database.py
        echo "✅ Database created"
    else
        echo "❌ create_database.py not found. Please create the database manually."
    fi
fi

echo ""
echo "🎯 Choose deployment option:"
echo "1. Local Development (Flask dev server)"
echo "2. Local Production Test (Gunicorn)"
echo "3. Show Production Deployment Instructions"
read -p "Enter your choice (1-3): " choice

case $choice in
    1)
        echo "🔧 Starting Flask development server..."
        echo "📱 Frontend: Open index.html in your browser"
        echo "🔗 API will be available at: http://127.0.0.1:5000"
        echo "Press Ctrl+C to stop the server"
        python3 api_server.py
        ;;
    2)
        echo "🏭 Starting Gunicorn production server..."
        echo "📱 Frontend: Open index.html in your browser"
        echo "🔗 API will be available at: http://127.0.0.1:8000"
        echo "Press Ctrl+C to stop the server"
        gunicorn --bind 127.0.0.1:8000 api_server:app
        ;;
    3)
        echo ""
        echo "🌐 PRODUCTION DEPLOYMENT OPTIONS:"
        echo "================================="
        echo ""
        echo "📋 Your project is ready for deployment with:"
        echo "   ✅ requirements.txt (with all dependencies)"
        echo "   ✅ Procfile (for platform deployment)"
        echo "   ✅ Gunicorn (production WSGI server)"
        echo ""
        echo "🚀 DEPLOYMENT PLATFORMS:"
        echo ""
        echo "1️⃣  HEROKU:"
        echo "   • Create account at heroku.com"
        echo "   • Install Heroku CLI"
        echo "   • Run: heroku create your-app-name"
        echo "   • Run: git push heroku main"
        echo "   • Your API will be at: https://your-app-name.herokuapp.com"
        echo ""
        echo "2️⃣  RAILWAY:"
        echo "   • Create account at railway.app"
        echo "   • Connect your GitHub repository"
        echo "   • Railway will auto-deploy using your Procfile"
        echo "   • Your API will be at: https://your-app.railway.app"
        echo ""
        echo "3️⃣  RENDER:"
        echo "   • Create account at render.com"
        echo "   • Create new Web Service from GitHub repo"
        echo "   • Build Command: pip install -r requirements.txt"
        echo "   • Start Command: gunicorn api_server:app"
        echo ""
        echo "4️⃣  DIGITALOCEAN APP PLATFORM:"
        echo "   • Create account at digitalocean.com"
        echo "   • Use App Platform with GitHub integration"
        echo "   • Configure using your Procfile"
        echo ""
        echo "📝 IMPORTANT NOTES:"
        echo "   • Update API URLs in your frontend JavaScript files"
        echo "   • Ensure CORS is properly configured for your domain"
        echo "   • Upload your database file or use a cloud database"
        echo "   • Consider using environment variables for configuration"
        echo ""
        ;;
    *)
        echo "❌ Invalid choice. Please run the script again."
        exit 1
        ;;
esac