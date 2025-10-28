#!/bin/bash

# AI Agents Platform Setup Script
# This script helps you set up the project quickly

echo "🚀 AI Agents Platform Setup"
echo "================================"
echo ""

# Check Python
echo "📋 Checking Python installation..."
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version)
    echo "✅ Python found: $PYTHON_VERSION"
else
    echo "❌ Python 3 not found. Please install Python 3.9 or higher."
    exit 1
fi

# Check Node.js
echo ""
echo "📋 Checking Node.js installation..."
if command -v node &> /dev/null; then
    NODE_VERSION=$(node --version)
    echo "✅ Node.js found: $NODE_VERSION"
else
    echo "❌ Node.js not found. Please install Node.js 18 or higher."
    exit 1
fi

# Check PostgreSQL
echo ""
echo "📋 Checking PostgreSQL..."
if command -v psql &> /dev/null; then
    PSQL_VERSION=$(psql --version)
    echo "✅ PostgreSQL found: $PSQL_VERSION"
else
    echo "⚠️  PostgreSQL not found. You'll need to install it separately."
fi

echo ""
echo "================================"
echo "📦 Installing Dependencies"
echo "================================"

# Backend dependencies
echo ""
echo "Installing Python dependencies..."
pip3 install -r requirements.txt

if [ $? -eq 0 ]; then
    echo "✅ Python dependencies installed"
else
    echo "❌ Failed to install Python dependencies"
    exit 1
fi

# Frontend dependencies
echo ""
echo "Installing Node.js dependencies..."
cd frontend
npm install

if [ $? -eq 0 ]; then
    echo "✅ Node.js dependencies installed"
else
    echo "❌ Failed to install Node.js dependencies"
    exit 1
fi

cd ..

# Environment setup
echo ""
echo "================================"
echo "⚙️  Environment Configuration"
echo "================================"

if [ ! -f .env ]; then
    echo ""
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "✅ .env file created"
    echo ""
    echo "⚠️  IMPORTANT: Edit .env file and set:"
    echo "   - SECRET_KEY"
    echo "   - JWT_SECRET_KEY"
    echo "   - DATABASE_URL"
    echo "   - Other API keys as needed"
else
    echo "✅ .env file already exists"
fi

if [ ! -f frontend/.env.local ]; then
    echo ""
    echo "Frontend .env.local already configured"
else
    echo "✅ Frontend .env.local already exists"
fi

echo ""
echo "================================"
echo "✅ Setup Complete!"
echo "================================"
echo ""
echo "📚 Next Steps:"
echo ""
echo "1. Configure your .env file:"
echo "   nano .env"
echo ""
echo "2. Set up PostgreSQL database:"
echo "   createdb ai_agents_db"
echo ""
echo "3. Start the backend:"
echo "   python3 main.py"
echo ""
echo "4. In a new terminal, start the frontend:"
echo "   cd frontend && npm run dev"
echo ""
echo "5. Open http://localhost:3000 in your browser"
echo ""
echo "📖 For detailed instructions, see:"
echo "   - QUICKSTART.md (Quick start guide)"
echo "   - README.md (Full documentation)"
echo "   - PROJECT_SUMMARY.md (Project overview)"
echo ""
echo "🎉 Happy coding!"
