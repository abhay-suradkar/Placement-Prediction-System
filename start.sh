#!/bin/bash
# Placement Prediction System - Start Script

echo "╔══════════════════════════════════════════════════════╗"
echo "║     🎓 Placement Prediction System - Startup         ║"
echo "╚══════════════════════════════════════════════════════╝"
echo ""

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 not found. Please install Python 3.8+"
    exit 1
fi

# Train model if not exists
if [ ! -f "ml/model.pkl" ]; then
    echo "🤖 Training ML model..."
    python3 ml/train_model.py
    echo ""
fi

# Initialize database
echo "🗄️  Initializing database..."
python3 database/db.py
echo ""

# Start backend server
echo "🚀 Starting API server on http://localhost:8000"
echo "🌐 Open frontend/index.html in your browser"
echo ""
echo "📌 Default admin credentials: admin / admin123"
echo ""
echo "Press Ctrl+C to stop the server"
echo "──────────────────────────────────────────────────────"
python3 -m backend.main
