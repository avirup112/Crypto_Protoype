#!/bin/bash

echo "🛡️ Crypto Scam Detector - Setup Script"
echo "========================================"

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

echo "✅ Docker and Docker Compose are installed"

# Create .env file if it doesn't exist
if [ ! -f backend/.env ]; then
    echo "📝 Creating .env file from template..."
    cp backend/.env.example backend/.env
    echo "⚠️  Please edit backend/.env and add your GROQ_API_KEY"
    read -p "Press enter to continue after editing .env file..."
fi

# Check if ML model exists
if [ ! -f backend/ml_models/isolation_forest.pkl ]; then
    echo "⚠️  ML model not found!"
    echo "Please run the Jupyter notebook to train the model:"
    echo "  cd experiment"
    echo "  pip install -r requirements.txt"
    echo "  jupyter notebook crypto_experiments.ipynb"
    echo ""
    read -p "Have you trained the model? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "Please train the model first, then run this script again."
        exit 1
    fi
fi

echo "🚀 Starting services with Docker Compose..."
docker-compose up --build -d

echo ""
echo "⏳ Waiting for services to start..."
sleep 10

echo ""
echo "✅ Setup complete!"
echo ""
echo "📍 Access points:"
echo "   Frontend: http://localhost:3000"
echo "   Backend API: http://localhost:8000"
echo "   Admin Panel: http://localhost:8000/admin"
echo ""
echo "📊 To view logs:"
echo "   docker-compose logs -f"
echo ""
echo "🛑 To stop services:"
echo "   docker-compose down"
echo ""
echo "Happy scam hunting! 🔍"
