# Sequential Task Agent – Investment Analyst

## Overview
A full-stack AI investment research assistant that runs **7 sequential analysis tasks** using Google Gemini, orchestrated via a Flask backend and presented through a Streamlit UI.

---

## Architecture
```
┌───────────────────────────────────────────┐
│          Streamlit UI  (port 8501)         │
│  ┌─────────────────────────────────────┐  │
│  │  🤖 Agent Runner  │  💬 Q&A  │  ℹ️  │  │
│  └─────────────────────────────────────┘  │
└──────────────────┬────────────────────────┘
                   │ HTTP / SSE
┌──────────────────▼────────────────────────┐
│          Flask API  (port 5050)            │
│  POST /run_all  →  SSE stream              │
│  POST /run_task →  single task             │
│  POST /quick_insight                       │
│  GET  /tasks                               │
│  GET  /health                              │
└──────────────────┬────────────────────────┘
                   │
┌──────────────────▼────────────────────────┐
│          Google Gemini AI                  │
│  Model: gemini-2.0-flash-lite              │
└───────────────────────────────────────────┘
```

## The 7 Research Tasks
1. 🌍 **Macro Economic Scan** — GDP, interest rates, sector trends
2. 🏢 **Company Profile** — Business model, moat, management quality
3. 📊 **Financial Analysis** — Revenue, margins, FCF, ratios
4. 📈 **Technical Analysis** — Price action, indicators, support/resistance
5. ⚠️ **Risk Assessment** — Regulatory, competitive, macro, ESG
6. 💰 **Valuation** — DCF, P/E, EV/EBITDA, comparable companies
7. 🎯 **Investment Thesis** — BUY/HOLD/SELL with catalysts & time horizon

---

## Quick Start

### Windows
```bat
double-click  start.bat
```
or in PowerShell:
```powershell
.\start.ps1
```

### Linux / macOS
```bash
chmod +x start.sh && ./start.sh
```

### Manual (two terminals)
```bash
# Terminal 1 — Flask backend
python app.py

# Terminal 2 — Streamlit UI
streamlit run streamlit_app.py
```

---

## Configuration
Edit `.env` to change settings:
```
GEMINI_API_KEY=your_key_here
GEMINI_MODEL=gemini-2.0-flash-lite
FLASK_PORT=5050
```

## Requirements
- Python 3.10+
- Internet connection (Gemini API)
- Dependencies installed via `pip install -r requirements.txt`

## Files
| File | Description |
|------|-------------|
| `app.py` | Flask API backend |
| `streamlit_app.py` | Streamlit UI frontend |
| `requirements.txt` | Python dependencies |
| `.env` | Configuration & API key |
| `start.bat` | Windows launcher |
| `start.ps1` | PowerShell launcher |
| `start.sh` | Linux/macOS launcher |
