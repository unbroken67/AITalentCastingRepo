#!/bin/bash
# Backend startup script

cd /workspaces/agentx-hackathon-gcp-template-opus5/talent-casting/backend

echo "🚀 Starting TalentScout AI Backend..."
echo "📍 API will be available at: http://localhost:8000"
echo "📚 API Documentation: http://localhost:8000/docs"
echo ""

python main.py
