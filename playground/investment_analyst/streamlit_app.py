"""
Sequential Task Agent – Investment Analyst
Streamlit Frontend UI
"""

import os
import json
import time
import requests
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from datetime import datetime

# ─── Page Config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Investment Analyst Agent",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "About": "Sequential Task Agent – Investment Analyst | Powered by Gemini AI",
    },
)

# ─── Constants ────────────────────────────────────────────────────────────────
FLASK_URL = os.getenv("FLASK_URL", "http://localhost:5050")

TASK_ICONS = {
    "macro_scan":        "🌍",
    "company_profile":   "🏢",
    "financial_analysis":"📊",
    "technical_analysis":"📈",
    "risk_assessment":   "⚠️",
    "valuation":         "💰",
    "investment_thesis": "🎯",
}

STATUS_COLOR = {
    "pending":    "#6b7280",
    "running":    "#f59e0b",
    "done":       "#10b981",
    "error":      "#ef4444",
}

# ─── Custom CSS ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* ── Global ── */
[data-testid="stAppViewContainer"] {
    background: #0f172a;
}
[data-testid="stSidebar"] {
    background: #1e293b;
    border-right: 1px solid #334155;
}
.block-container {
    padding-top: 1.5rem;
    padding-bottom: 2rem;
}

/* ── Typography ── */
h1, h2, h3, h4 { color: #f1f5f9 !important; }
p, li, span     { color: #cbd5e1; }
label           { color: #94a3b8 !important; }

/* ── Task Card ── */
.task-card {
    background: #1e293b;
    border: 1px solid #334155;
    border-radius: 10px;
    padding: 14px 18px;
    margin-bottom: 10px;
    transition: border-color 0.3s;
}
.task-card.running  { border-color: #f59e0b; box-shadow: 0 0 8px #f59e0b44; }
.task-card.done     { border-color: #10b981; }
.task-card.error    { border-color: #ef4444; }

.task-title {
    font-size: 15px;
    font-weight: 600;
    color: #f1f5f9;
}
.task-status {
    font-size: 12px;
    padding: 2px 8px;
    border-radius: 20px;
    font-weight: 500;
}
.status-pending  { background:#374151; color:#9ca3af; }
.status-running  { background:#78350f; color:#fcd34d; }
.status-done     { background:#064e3b; color:#6ee7b7; }
.status-error    { background:#7f1d1d; color:#fca5a5; }

/* ── Result Box ── */
.result-box {
    background: #0f172a;
    border: 1px solid #1e3a5f;
    border-radius: 8px;
    padding: 20px;
    color: #e2e8f0;
    font-size: 14px;
    line-height: 1.7;
    margin-top: 8px;
}

/* ── Progress Bar ── */
.progress-track {
    background: #1e293b;
    border-radius: 999px;
    height: 8px;
    margin: 10px 0;
    overflow: hidden;
}
.progress-fill {
    height: 100%;
    border-radius: 999px;
    background: linear-gradient(90deg, #3b82f6, #10b981);
    transition: width 0.5s ease;
}

/* ── Metric Cards ── */
.metric-row {
    display: flex;
    gap: 12px;
    margin-bottom: 16px;
}
.metric-card {
    background: #1e293b;
    border: 1px solid #334155;
    border-radius: 10px;
    padding: 14px 20px;
    flex: 1;
    text-align: center;
}
.metric-value {
    font-size: 26px;
    font-weight: 700;
    color: #38bdf8;
}
.metric-label {
    font-size: 12px;
    color: #64748b;
    margin-top: 2px;
}

/* ── Input fields ── */
input, textarea, select {
    background: #1e293b !important;
    color: #f1f5f9 !important;
    border: 1px solid #334155 !important;
}

/* ── Buttons ── */
.stButton > button {
    background: linear-gradient(135deg, #3b82f6, #1d4ed8);
    color: #fff;
    border: none;
    border-radius: 8px;
    font-weight: 600;
    padding: 10px 24px;
    width: 100%;
    transition: opacity 0.2s;
}
.stButton > button:hover { opacity: 0.85; }

/* ── Sidebar Logo ── */
.sidebar-logo {
    text-align: center;
    padding: 20px 10px 10px;
    font-size: 36px;
}
.sidebar-title {
    text-align: center;
    font-size: 17px;
    font-weight: 700;
    color: #f1f5f9;
    margin-bottom: 2px;
}
.sidebar-sub {
    text-align: center;
    font-size: 12px;
    color: #64748b;
    margin-bottom: 20px;
}

/* ── Divider ── */
hr { border-color: #1e293b !important; }
</style>
""", unsafe_allow_html=True)


# ─── Session State Defaults ───────────────────────────────────────────────────
def init_state():
    defaults = {
        "tasks":           [],
        "task_results":    {},
        "task_statuses":   {},
        "summary":         "",
        "running":         False,
        "done":            False,
        "current_task":    "",
        "ticker":          "",
        "progress":        0,
        "qa_history":      [],
        "tab":             "agent",
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_state()


# ─── Helpers ──────────────────────────────────────────────────────────────────
def api_get(path: str):
    try:
        r = requests.get(f"{FLASK_URL}{path}", timeout=10)
        return r.json()
    except Exception as e:
        return {"error": str(e)}


def api_post(path: str, payload: dict):
    try:
        r = requests.post(f"{FLASK_URL}{path}", json=payload, timeout=120)
        return r.json()
    except Exception as e:
        return {"error": str(e)}


def check_backend() -> bool:
    try:
        r = requests.get(f"{FLASK_URL}/health", timeout=4)
        return r.status_code == 200
    except Exception:
        return False


def status_badge(status: str) -> str:
    return f'<span class="task-status status-{status}">{status.upper()}</span>'


def render_task_card(task: dict, status: str, result: str = ""):
    icon  = TASK_ICONS.get(task["id"], "🔍")
    cls   = f"task-card {status}"
    badge = status_badge(status)
    html  = f"""
    <div class="{cls}">
        <div style="display:flex;justify-content:space-between;align-items:center;">
            <span class="task-title">{icon} {task['title']}</span>
            {badge}
        </div>
        <div style="font-size:12px;color:#64748b;margin-top:4px;">{task['desc']}</div>
    </div>
    """
    return html


def progress_bar_html(pct: int) -> str:
    return f"""
    <div class="progress-track">
        <div class="progress-fill" style="width:{pct}%"></div>
    </div>
    <div style="font-size:12px;color:#64748b;text-align:right;margin-top:2px;">{pct}% complete</div>
    """


def run_all_sequential(ticker: str, extra: str):
    """Call Flask /run_all SSE endpoint and update session state."""
    tasks_data = api_get("/tasks").get("tasks", [])
    if not tasks_data:
        st.error("Could not load task list from backend.")
        return

    total = len(tasks_data)
    st.session_state.tasks          = tasks_data
    st.session_state.task_results   = {}
    st.session_state.task_statuses  = {t["id"]: "pending" for t in tasks_data}
    st.session_state.summary        = ""
    st.session_state.done           = False
    st.session_state.progress       = 0

    try:
        with requests.post(
            f"{FLASK_URL}/run_all",
            json={"ticker": ticker, "extra_context": extra},
            stream=True,
            timeout=600,
        ) as resp:
            for raw_line in resp.iter_lines():
                if not raw_line:
                    continue
                line = raw_line.decode("utf-8") if isinstance(raw_line, bytes) else raw_line
                if not line.startswith("data:"):
                    continue
                payload = json.loads(line[5:].strip())
                event   = payload.get("event")

                if event == "task_start":
                    task_id = payload["task_id"]
                    st.session_state.task_statuses[task_id] = "running"
                    st.session_state.current_task = payload["title"]

                elif event == "task_done":
                    task_id = payload["task_id"]
                    st.session_state.task_statuses[task_id] = "done"
                    st.session_state.task_results[task_id]  = payload["result"]
                    done_count = sum(1 for s in st.session_state.task_statuses.values() if s == "done")
                    st.session_state.progress = int(done_count / total * 100)

                elif event == "task_error":
                    task_id = payload["task_id"]
                    st.session_state.task_statuses[task_id] = "error"
                    st.session_state.task_results[task_id]  = f"❌ Error: {payload.get('error')}"

                elif event == "summary":
                    st.session_state.summary = payload["result"]

                elif event == "done":
                    st.session_state.done    = True
                    st.session_state.running = False
                    st.session_state.progress = 100

                st.rerun()
    except Exception as e:
        st.error(f"Stream error: {e}")
        st.session_state.running = False


# ─── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="sidebar-logo">📈</div>', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-title">Investment Analyst Agent</div>', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-sub">Powered by Gemini AI</div>', unsafe_allow_html=True)
    st.markdown("---")

    # Backend status
    backend_ok = check_backend()
    if backend_ok:
        st.markdown("🟢 **Backend:** Connected")
    else:
        st.markdown("🔴 **Backend:** Offline — start `app.py` first")

    st.markdown("---")

    # Navigation
    st.markdown("### Navigation")
    nav = st.radio(
        "Go to",
        ["🤖 Agent Runner", "💬 Quick Insight Q&A", "ℹ️ About"],
        label_visibility="collapsed",
    )
    st.markdown("---")

    # Settings
    st.markdown("### Settings")
    flask_url_input = st.text_input("Flask API URL", value=FLASK_URL, key="flask_url_input")
    if flask_url_input != FLASK_URL:
        FLASK_URL = flask_url_input

    st.markdown("---")
    st.markdown(
        "<div style='font-size:11px;color:#475569;text-align:center;'>"
        "Sequential Task Agent v1.0<br>© 2025 Investment Analyst AI</div>",
        unsafe_allow_html=True,
    )


# ─── Main Area ────────────────────────────────────────────────────────────────
st.markdown(
    "<h1 style='margin-bottom:4px;'>📈 Sequential Task Agent</h1>"
    "<p style='color:#64748b;margin-top:0;'>AI-powered Investment Analyst — 7 sequential research tasks</p>",
    unsafe_allow_html=True,
)
st.markdown("---")

# ══════════════════════════════════════════════════════════════════════════════
# TAB 1 — AGENT RUNNER
# ══════════════════════════════════════════════════════════════════════════════
if nav == "🤖 Agent Runner":

    # ── Input Row ────────────────────────────────────────────────────────────
    col_a, col_b = st.columns([1, 2])
    with col_a:
        ticker_input = st.text_input(
            "Stock Ticker / Asset",
            placeholder="e.g. AAPL, TSLA, BTC",
            key="ticker_input",
        ).upper().strip()
    with col_b:
        extra_input = st.text_area(
            "Additional Context (optional)",
            placeholder="e.g. Focus on Q2 2025 earnings, ESG concerns, acquisition rumours…",
            height=70,
            key="extra_input",
        )

    col_run, col_reset = st.columns([3, 1])
    with col_run:
        run_btn = st.button(
            "🚀 Run Full Investment Analysis",
            disabled=not backend_ok or st.session_state.running or not ticker_input,
        )
    with col_reset:
        reset_btn = st.button("🔄 Reset", disabled=st.session_state.running)

    if reset_btn:
        for k in ["tasks", "task_results", "task_statuses", "summary", "running", "done",
                  "current_task", "ticker", "progress"]:
            st.session_state[k] = [] if k == "tasks" else ({} if "results" in k or "statuses" in k else ("" if isinstance(st.session_state[k], str) else False if isinstance(st.session_state[k], bool) else 0))
        st.rerun()

    if run_btn and ticker_input:
        st.session_state.ticker  = ticker_input
        st.session_state.running = True
        st.rerun()

    # ── Trigger background execution ─────────────────────────────────────────
    if st.session_state.running and not st.session_state.done:
        run_all_sequential(st.session_state.ticker, extra_input)

    # ── Progress Area ─────────────────────────────────────────────────────────
    if st.session_state.ticker:
        st.markdown(f"### Analysis: `{st.session_state.ticker}`")

        # Metrics row
        done_count  = sum(1 for s in st.session_state.task_statuses.values() if s == "done")
        err_count   = sum(1 for s in st.session_state.task_statuses.values() if s == "error")
        total_tasks = len(st.session_state.tasks)

        m1, m2, m3, m4 = st.columns(4)
        with m1:
            st.metric("Total Tasks", total_tasks or 7)
        with m2:
            st.metric("✅ Completed", done_count)
        with m3:
            st.metric("❌ Errors", err_count)
        with m4:
            st.metric("Progress", f"{st.session_state.progress}%")

        # Progress bar
        st.markdown(progress_bar_html(st.session_state.progress), unsafe_allow_html=True)

        if st.session_state.running:
            st.info(f"⏳ Running: **{st.session_state.current_task}** …")

        st.markdown("---")

        # ── Task Panels ───────────────────────────────────────────────────────
        st.markdown("#### 🔬 Task Results")

        if st.session_state.tasks:
            for task in st.session_state.tasks:
                tid    = task["id"]
                status = st.session_state.task_statuses.get(tid, "pending")
                result = st.session_state.task_results.get(tid, "")

                st.markdown(render_task_card(task, status, result), unsafe_allow_html=True)

                if result:
                    with st.expander(f"📄 View {task['title']} Analysis", expanded=(status == "done" and not st.session_state.running)):
                        st.markdown(
                            f'<div class="result-box">{result}</div>',
                            unsafe_allow_html=True,
                        )
        else:
            # Pre-run preview
            tasks_preview = api_get("/tasks").get("tasks", [])
            if tasks_preview:
                st.session_state.tasks = tasks_preview
                for task in tasks_preview:
                    st.markdown(render_task_card(task, "pending"), unsafe_allow_html=True)

        # ── Executive Summary ─────────────────────────────────────────────────
        if st.session_state.summary:
            st.markdown("---")
            st.markdown("### 📋 Executive Summary")
            st.markdown(
                f'<div class="result-box" style="border-color:#3b82f6;">'
                f'{st.session_state.summary}'
                f'</div>',
                unsafe_allow_html=True,
            )

        # ── Radar Chart ───────────────────────────────────────────────────────
        if st.session_state.done and len(st.session_state.task_results) >= 5:
            st.markdown("---")
            st.markdown("### 📊 Analysis Coverage Radar")

            categories  = ["Macro", "Company", "Financials", "Technical", "Risk", "Valuation", "Thesis"]
            task_ids    = ["macro_scan", "company_profile", "financial_analysis",
                          "technical_analysis", "risk_assessment", "valuation", "investment_thesis"]
            completions = [1 if st.session_state.task_statuses.get(t) == "done" else 0 for t in task_ids]
            coverage    = [len(st.session_state.task_results.get(t, "")) / 100 for t in task_ids]
            coverage_capped = [min(c, 10) for c in coverage]

            fig = go.Figure()
            fig.add_trace(go.Scatterpolar(
                r=coverage_capped + [coverage_capped[0]],
                theta=categories + [categories[0]],
                fill="toself",
                name="Analysis Depth",
                line_color="#3b82f6",
                fillcolor="rgba(59,130,246,0.15)",
            ))
            fig.update_layout(
                polar=dict(
                    bgcolor="#1e293b",
                    radialaxis=dict(visible=True, range=[0, 10], color="#64748b"),
                    angularaxis=dict(color="#94a3b8"),
                ),
                paper_bgcolor="#0f172a",
                plot_bgcolor="#0f172a",
                font=dict(color="#94a3b8"),
                showlegend=False,
                height=380,
                margin=dict(l=40, r=40, t=40, b=40),
            )
            st.plotly_chart(fig, use_container_width=True)

        # ── Download Report ───────────────────────────────────────────────────
        if st.session_state.done and st.session_state.task_results:
            st.markdown("---")
            report_lines = [f"# Investment Research Report: {st.session_state.ticker}",
                           f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M UTC')}", ""]
            if st.session_state.summary:
                report_lines += ["## Executive Summary", st.session_state.summary, ""]
            for task in st.session_state.tasks:
                result = st.session_state.task_results.get(task["id"], "")
                if result:
                    report_lines += [f"## {task['title']}", result, ""]

            report_md = "\n".join(report_lines)
            st.download_button(
                "⬇️ Download Full Report (.md)",
                data=report_md,
                file_name=f"{st.session_state.ticker}_investment_report_{datetime.now().strftime('%Y%m%d')}.md",
                mime="text/markdown",
            )


# ══════════════════════════════════════════════════════════════════════════════
# TAB 2 — Q&A
# ══════════════════════════════════════════════════════════════════════════════
elif nav == "💬 Quick Insight Q&A":
    st.markdown("### 💬 Quick Investment Q&A")
    st.caption("Ask any investment question — the agent answers with professional analysis.")

    qa_ticker = st.text_input("Ticker (optional)", placeholder="AAPL", key="qa_ticker").upper().strip()
    qa_question = st.text_area(
        "Your Question",
        placeholder="What is Apple's competitive moat? How does rising inflation affect tech stocks?",
        height=100,
        key="qa_question",
    )

    if st.button("💡 Get Insight", disabled=not backend_ok or not qa_question):
        with st.spinner("Thinking…"):
            resp = api_post("/quick_insight", {"ticker": qa_ticker, "question": qa_question})
        if "error" in resp:
            st.error(resp["error"])
        else:
            st.session_state.qa_history.insert(0, {
                "ticker":   qa_ticker or "General",
                "question": qa_question,
                "answer":   resp["result"],
                "ts":       datetime.now().strftime("%H:%M"),
            })

    # History
    if st.session_state.qa_history:
        st.markdown("---")
        st.markdown("#### Conversation History")
        for item in st.session_state.qa_history:
            with st.expander(f"[{item['ts']}] {item['ticker']}: {item['question'][:60]}…", expanded=(st.session_state.qa_history.index(item) == 0)):
                st.markdown(f"**Q:** {item['question']}")
                st.markdown("---")
                st.markdown(item["answer"])
        if st.button("🗑️ Clear History"):
            st.session_state.qa_history = []
            st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
# TAB 3 — ABOUT
# ══════════════════════════════════════════════════════════════════════════════
elif nav == "ℹ️ About":
    st.markdown("### ℹ️ About This Agent")
    st.markdown("""
<div class="result-box">

## Sequential Task Agent — Investment Analyst

This tool uses a **multi-step sequential AI pipeline** to conduct full investment research on any publicly traded asset.

### How It Works
1. You enter a **ticker symbol** (e.g. `AAPL`, `TSLA`, `NVDA`)
2. The agent runs **7 sequential analysis tasks**, each building on the previous
3. Each task is processed by **Gemini AI** with a specialised investment research prompt
4. At the end, an **Executive Summary** synthesises all findings

### The 7 Research Tasks
| # | Task | Focus |
|---|------|-------|
| 1 | 🌍 Macro Economic Scan | GDP, rates, sector trends |
| 2 | 🏢 Company Profile | Business model, moat, management |
| 3 | 📊 Financial Analysis | Revenue, margins, cash flow, ratios |
| 4 | 📈 Technical Analysis | Price action, indicators, trends |
| 5 | ⚠️ Risk Assessment | All risk categories |
| 6 | 💰 Valuation | DCF, P/E, EV/EBITDA, comparables |
| 7 | 🎯 Investment Thesis | BUY / HOLD / SELL + catalysts |

### Technology Stack
- **Backend:** Python Flask (REST API + Server-Sent Events)
- **AI Model:** Google Gemini (gemini-2.0-flash-lite)
- **Frontend:** Streamlit
- **Charts:** Plotly

### Quick Q&A
Use the **Quick Insight** tab to ask free-form investment questions about any ticker or general market topic.

</div>
""", unsafe_allow_html=True)
