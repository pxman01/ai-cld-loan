#!/bin/bash

# Loan Application Multi-service Runner

set -e

# Load environment variables
if [ -f .env ]; then
    export $(cat .env | grep -v '#' | xargs)
else
    echo "Error: .env file not found. Please create it from .env.example"
    exit 1
fi

# Function to print section headers
print_header() {
    echo ""
    echo "=================================="
    echo "$1"
    echo "=================================="
    echo ""
}

# Kill processes on exit
cleanup() {
    echo ""
    print_header "Cleaning up..."
    kill $BACKEND_PID $FRONTEND_PID 2>/dev/null || true
    echo "All services stopped"
}

trap cleanup EXIT

# Install dependencies if needed
print_header "Installing dependencies"
pip install -q -r requirements.txt

# Start FastAPI backend
print_header "Starting FastAPI Backend"
echo "Backend will run on: http://${FASTAPI_HOST}:${FASTAPI_PORT}"
python -m uvicorn backend.api:app --host ${FASTAPI_HOST} --port ${FASTAPI_PORT} --reload &
BACKEND_PID=$!
sleep 2

# Start Streamlit frontend
print_header "Starting Streamlit Frontend"
echo "Frontend will run on: http://localhost:${STREAMLIT_SERVER_PORT}"
streamlit run frontend/app.py --server.port=${STREAMLIT_SERVER_PORT} &
FRONTEND_PID=$!

print_header "Services Started"
echo "✓ API: http://${FASTAPI_HOST}:${FASTAPI_PORT}"
echo "✓ ChatBot UI: http://localhost:${STREAMLIT_SERVER_PORT}"
echo "✓ API Docs: http://${FASTAPI_HOST}:${FASTAPI_PORT}/docs"
echo ""
echo "Press Ctrl+C to stop all services"
echo ""

# Wait for processes
wait
