#!/bin/bash

# TalentScout AI - Backend Startup Script
# Starts the FastAPI backend server

echo "=================================================="
echo "TalentScout AI - Starting Backend Server"
echo "=================================================="

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "❌ Error: .env file not found!"
    echo "   Please create it: cp .env.example .env"
    echo "   Then add your OPENAI_API_KEY"
    exit 1
fi

# Check if OPENAI_API_KEY is set
if ! grep -q "OPENAI_API_KEY=sk-" .env; then
    echo "⚠️  Warning: OPENAI_API_KEY not configured in .env"
    echo "   The server will start but API calls will fail"
fi

# Add PostgreSQL to PATH
export PATH="/opt/homebrew/opt/postgresql@16/bin:$PATH"

# Start the server
echo ""
echo "🚀 Starting FastAPI server on http://localhost:8000"
echo "📖 API Documentation: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

python3 -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
