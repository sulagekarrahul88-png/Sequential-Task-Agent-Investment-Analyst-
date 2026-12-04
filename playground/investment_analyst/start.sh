#!/usr/bin/env bash
# Sequential Task Agent – Investment Analyst Launcher (Linux/macOS)

set -e
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$DIR"

echo "============================================="
echo " Sequential Task Agent -- Investment Analyst"
echo " Powered by Gemini AI"
echo "============================================="

# Install dependencies
echo "[1/3] Installing dependencies..."
pip install -r requirements.txt --quiet
echo "      Done."

# Start Flask backend
echo "[2/3] Starting Flask backend on http://localhost:5050 ..."
python app.py &
FLASK_PID=$!
sleep 3

# Start Streamlit
echo "[3/3] Starting Streamlit UI on http://localhost:8501 ..."
echo ""
echo "  Browser URL : http://localhost:8501"
echo "  Flask API   : http://localhost:5050"
echo ""
echo "  Press Ctrl+C to stop both services."
echo ""

streamlit run streamlit_app.py \
    --server.port 8501 \
    --server.headless false \
    --browser.gatherUsageStats false

# Cleanup Flask on exit
kill $FLASK_PID 2>/dev/null || true
