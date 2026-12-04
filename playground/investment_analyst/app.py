"""
Sequential Task Agent – Investment Analyst
Flask Backend: Orchestrates sequential AI analysis tasks using Gemini
"""

import os
import json
import time
import traceback
from datetime import datetime, timedelta
from typing import Optional

from flask import Flask, request, jsonify, Response, stream_with_context
from flask_cors import CORS
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()

# ─── Configuration ────────────────────────────────────────────────────────────
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL   = os.getenv("GEMINI_MODEL", "gemini-2.0-flash-lite")
FLASK_PORT     = int(os.getenv("FLASK_PORT", 5050))

genai.configure(api_key=GEMINI_API_KEY)

app = Flask(__name__)
CORS(app)

# ─── Gemini helper ────────────────────────────────────────────────────────────

def get_model(temperature: float = 0.7, max_tokens: int = 2048):
    return genai.GenerativeModel(
        model_name=GEMINI_MODEL,
        generation_config=genai.types.GenerationConfig(
            temperature=temperature,
            max_output_tokens=max_tokens,
        ),
    )


def call_gemini(prompt: str, temperature: float = 0.7, max_tokens: int = 2048) -> str:
    """Call Gemini and return text response."""
    model = get_model(temperature, max_tokens)
    response = model.generate_content(prompt)
    return response.text.strip()


# ─── Sequential Task Definitions ─────────────────────────────────────────────

TASKS = [
    {
        "id":    "macro_scan",
        "title": "🌍 Macro Economic Scan",
        "desc":  "Identify macro-economic trends, interest rate environment, GDP outlook, and sector tailwinds/headwinds.",
    },
    {
        "id":    "company_profile",
        "title": "🏢 Company Profile & Business Model",
        "desc":  "Analyse the company's business model, competitive moat, revenue streams, and management quality.",
    },
    {
        "id":    "financial_analysis",
        "title": "📊 Financial Statement Analysis",
        "desc":  "Deep-dive into revenue growth, margins, free cash flow, debt levels, and key financial ratios.",
    },
    {
        "id":    "technical_analysis",
        "title": "📈 Technical Analysis",
        "desc":  "Evaluate price action, moving averages, RSI, MACD, support/resistance, and volume trends.",
    },
    {
        "id":    "risk_assessment",
        "title": "⚠️ Risk Assessment",
        "desc":  "Identify key risks: regulatory, competitive, macro, liquidity, ESG, and black-swan scenarios.",
    },
    {
        "id":    "valuation",
        "title": "💰 Valuation & Price Target",
        "desc":  "Apply DCF, P/E, EV/EBITDA, and comparable company analysis to derive a fair value range.",
    },
    {
        "id":    "investment_thesis",
        "title": "🎯 Investment Thesis & Recommendation",
        "desc":  "Synthesise all prior analyses into a clear BUY / HOLD / SELL recommendation with catalysts and time horizon.",
    },
]


def build_prompt(task: dict, ticker: str, context: str, extra_context: str = "") -> str:
    base = f"""You are a Senior Investment Analyst at a top-tier hedge fund. 
You are conducting a **sequential, structured investment research process** for the asset: **{ticker}**.

---
### Task: {task['title']}
**Objective:** {task['desc']}

**Prior Analysis Context (from earlier tasks):**
{context if context else "No prior context — this is the first task."}

{f"**Additional User Notes:** {extra_context}" if extra_context else ""}

---
Provide a thorough, professional, well-structured analysis in **Markdown** format.
Use headers, bullet points, and tables where appropriate.
Be specific, data-driven, and concise. Avoid generic statements.
End your analysis with a short **Summary** section (2-3 sentences).
"""
    return base


# ─── Routes ───────────────────────────────────────────────────────────────────

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "model": GEMINI_MODEL, "tasks": len(TASKS)})


@app.route("/tasks", methods=["GET"])
def list_tasks():
    return jsonify({"tasks": TASKS})


@app.route("/run_task", methods=["POST"])
def run_task():
    """Run a single task given its id, ticker, and accumulated context."""
    data        = request.json or {}
    task_id     = data.get("task_id")
    ticker      = data.get("ticker", "UNKNOWN").upper()
    context     = data.get("context", "")
    extra       = data.get("extra_context", "")

    task = next((t for t in TASKS if t["id"] == task_id), None)
    if not task:
        return jsonify({"error": f"Unknown task_id: {task_id}"}), 400

    try:
        prompt   = build_prompt(task, ticker, context, extra)
        result   = call_gemini(prompt, temperature=0.6, max_tokens=3000)
        return jsonify({
            "task_id":  task_id,
            "title":    task["title"],
            "result":   result,
            "ticker":   ticker,
            "ts":       datetime.utcnow().isoformat(),
        })
    except Exception as exc:
        return jsonify({"error": str(exc), "trace": traceback.format_exc()}), 500


@app.route("/run_all", methods=["POST"])
def run_all():
    """
    Stream Server-Sent Events running all tasks sequentially.
    Each event contains JSON with the task result.
    """
    data   = request.json or {}
    ticker = data.get("ticker", "UNKNOWN").upper()
    extra  = data.get("extra_context", "")

    def generate():
        accumulated_context = ""
        for idx, task in enumerate(TASKS):
            # Send 'start' event
            yield f"data: {json.dumps({'event': 'task_start', 'task_id': task['id'], 'title': task['title'], 'index': idx, 'total': len(TASKS)})}\n\n"
            try:
                prompt = build_prompt(task, ticker, accumulated_context, extra)
                result = call_gemini(prompt, temperature=0.6, max_tokens=3000)
                accumulated_context += f"\n\n### {task['title']}\n{result[:800]}…"  # keep context compact

                payload = {
                    "event":   "task_done",
                    "task_id": task["id"],
                    "title":   task["title"],
                    "result":  result,
                    "index":   idx,
                    "total":   len(TASKS),
                    "ticker":  ticker,
                    "ts":      datetime.utcnow().isoformat(),
                }
                yield f"data: {json.dumps(payload)}\n\n"
            except Exception as exc:
                err_payload = {
                    "event":   "task_error",
                    "task_id": task["id"],
                    "title":   task["title"],
                    "error":   str(exc),
                    "index":   idx,
                }
                yield f"data: {json.dumps(err_payload)}\n\n"

        # Final summary
        try:
            summary_prompt = f"""You are a Senior Investment Analyst.
Based on the following sequential investment research for **{ticker}**, write a **1-page Executive Summary** in Markdown.
Include: overall recommendation, top 3 catalysts, top 3 risks, valuation range, and time horizon.

Research Context:
{accumulated_context}
"""
            summary = call_gemini(summary_prompt, temperature=0.5, max_tokens=1500)
            yield f"data: {json.dumps({'event': 'summary', 'result': summary, 'ticker': ticker})}\n\n"
        except Exception as exc:
            yield f"data: {json.dumps({'event': 'summary_error', 'error': str(exc)})}\n\n"

        yield f"data: {json.dumps({'event': 'done', 'ticker': ticker})}\n\n"

    return Response(
        stream_with_context(generate()),
        mimetype="text/event-stream",
        headers={
            "Cache-Control":    "no-cache",
            "X-Accel-Buffering": "no",
        },
    )


@app.route("/quick_insight", methods=["POST"])
def quick_insight():
    """Answer a free-form investment question about a ticker."""
    data    = request.json or {}
    ticker  = data.get("ticker", "").upper()
    question = data.get("question", "")
    if not question:
        return jsonify({"error": "question is required"}), 400

    prompt = f"""You are a Senior Investment Analyst.
Ticker: **{ticker if ticker else 'General Market'}**
Question: {question}

Provide a concise, professional answer in Markdown. Be specific, data-driven, and direct.
"""
    try:
        result = call_gemini(prompt, temperature=0.7, max_tokens=1500)
        return jsonify({"result": result, "ticker": ticker, "question": question})
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


if __name__ == "__main__":
    print(f"🚀 Investment Analyst API running on port {FLASK_PORT}")
    print(f"   Model : {GEMINI_MODEL}")
    app.run(host="0.0.0.0", port=FLASK_PORT, debug=False)
