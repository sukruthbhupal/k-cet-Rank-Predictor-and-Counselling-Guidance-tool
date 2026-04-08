#!/bin/bash

# 🎓 KCET RANK PREDICTOR - ONE-CLICK STARTUP
# This script automatically starts backend and frontend without terminal interaction

echo "╔════════════════════════════════════════════════════════════════╗"
echo "║       KCET RANK PREDICTOR - AUTOMATIC STARTUP                 ║"
echo "║    Starting backend and frontend servers...                   ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""

# Get project directory
PROJECT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$PROJECT_DIR"

echo "📁 Project: $PROJECT_DIR"
echo ""

# Function to check if port is in use
is_port_in_use() {
    lsof -Pi :$1 -sTCP:LISTEN -t >/dev/null 2>&1
    return $?
}

# Kill existing processes
echo "🔍 Checking for existing processes..."
if is_port_in_use 8000; then
    echo "   Stopping backend on port 8000..."
    lsof -ti:8000 | xargs kill -9 2>/dev/null || true
    sleep 1
fi

if is_port_in_use 5500; then
    echo "   Stopping frontend on port 5500..."
    lsof -ti:5500 | xargs kill -9 2>/dev/null || true
    sleep 1
fi
echo ""

# Start Backend
echo "🔧 Starting Backend Server on port 8000..."
cd "$PROJECT_DIR/backend"

# Check if venv exists
if [ ! -d "venv" ]; then
    echo "   Creating virtual environment..."
    python3 -m venv venv
    source venv/bin/activate
    pip install -q -r requirements.txt
else
    source venv/bin/activate
fi

# Start backend in background
python app.py > /tmp/backend.log 2>&1 &
BACKEND_PID=$!
echo "   ✅ Backend started (PID: $BACKEND_PID)"
echo ""

# Wait for backend
sleep 3

# Start Frontend
echo "📱 Starting Frontend Server on port 5500..."
cd "$PROJECT_DIR/frontend"
python3 -m http.server 5500 > /tmp/frontend.log 2>&1 &
FRONTEND_PID=$!
echo "   ✅ Frontend started (PID: $FRONTEND_PID)"
echo ""

sleep 2

# Display completion message
echo "╔════════════════════════════════════════════════════════════════╗"
echo "║               ✅ APPLICATION STARTED SUCCESSFULLY!            ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""
echo "🌐 OPEN IN YOUR BROWSER:"
echo "   👉 http://localhost:5500/index_enhanced.html"
echo ""
echo "✨ WHAT YOU CAN DO:"
echo "   1. Click 'Predictor' tab"
echo "   2. Enter marks (Physics, Chemistry, Math, Board %)"
echo "   3. Select category"
echo "   4. Click 'Predict My Rank'"
echo "   5. Find matching colleges!"
echo ""
echo "📊 USEFUL LINKS:"
echo "   Backend Health: http://localhost:8000/health"
echo "   Prediction API: http://localhost:8000/predict-rank"
echo ""
echo "� PROCESS INFO:"
echo "   Backend  PID: $BACKEND_PID"
echo "   Frontend PID: $FRONTEND_PID"
echo ""
echo "📂 LOG FILES (for debugging):"
echo "   Backend:  /tmp/backend.log"
echo "   Frontend: /tmp/frontend.log"
echo ""
echo "═══════════════════════════════════════════════════════════════"
echo "Application is running in background. You can close this window."
echo "To stop: Run 'kill $BACKEND_PID $FRONTEND_PID' in terminal"
echo "═══════════════════════════════════════════════════════════════"
echo ""

# Check if backend started successfully
if ! kill -0 $BACKEND_PID 2>/dev/null; then
    echo "❌ Backend failed to start!"
    echo "Logs:"
    cat /tmp/kcet_backend.log
    exit 1
fi

# Test backend health
HEALTH=$(curl -sS http://127.0.0.1:8000/health -m 3 2>/dev/null || echo "")
if echo "$HEALTH" | grep -q "healthy"; then
    MODEL_LOADED=$(echo "$HEALTH" | grep -o '"model_loaded":[^,}]*' || echo "unknown")
    DATA_LOADED=$(echo "$HEALTH" | grep -o '"cutoff_data_loaded":[^,}]*' || echo "unknown")
    COLLEGES=$(echo "$HEALTH" | grep -o '"total_colleges":[^,}]*' || echo "0")
    echo "✓ Backend running! (model_loaded: $MODEL_LOADED, data_loaded: $DATA_LOADED, colleges: $COLLEGES)"
else
    echo "⚠️  Backend returned error. Check logs:"
    tail -n 20 /tmp/kcet_backend.log
fi

echo ""

# Start Frontend Server (port 8080)
echo "🌐 Starting Frontend Server (port 8080)..."
echo "   Open your browser: http://localhost:8080"
echo ""
echo "📋 To see Backend logs: tail -f /tmp/kcet_backend.log"
echo "❌ To stop: Press Ctrl+C"
echo ""
echo "================================================"
echo ""

cd frontend
$VENV_PYTHON -m http.server 8080 --bind 127.0.0.1

# Cleanup on exit
trap 'echo "Shutting down..."; kill $BACKEND_PID 2>/dev/null || true; exit 0' EXIT
