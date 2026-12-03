import html
import os
import requests
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from google import genai
from pydantic import BaseModel

from pdf_reader import load_pdf_text
from tickets import (
    close_ticket,
    closed_tickets,
    create_ticket,
    get_chat_id,
    get_tickets,
    has_open_ticket,
    open_tickets,
    total_tickets,
)

# 1. LOAD ENV VARIABLES
load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

# 2. INITIALIZE GEMINI CLIENT & FASTAPI
client = genai.Client(api_key=GOOGLE_API_KEY) if GOOGLE_API_KEY else None
app = FastAPI(title="AI Customer Support Bot")

# 3. LOAD PDF KNOWLEDGE BASE
pdf_content = load_pdf_text("knowledge_base/company_faq.pdf")


class Query(BaseModel):
    message: str
    chat_id: str


@app.get("/")
def home():
    return {"message": "AI Support Bot Running"}


@app.post("/chat")
def chat(query: Query):
    user_message = query.message.strip()
    lower_msg = user_message.lower()

    # CHECK IF USER ALREADY HAS AN OPEN TICKET
    if has_open_ticket(query.chat_id):
        return {
            "answer": (
                "👨‍💼 Your issue is currently being handled by a human support agent.\n\n"
                "Please wait for further assistance."
            ),
            "confidence": 1.0,
            "escalate": True,
        }

     # CHECK ESCALATION TRIGGERS FIRST
    escalation_keywords = [
        "manager",
        "angry",
        "complaint",
        "human",
        "charged twice",
        "agent",
    ]
    needs_escalation = any(word in lower_msg for word in escalation_keywords)

    # GENERATE AI RESPONSE USING PDF KNOWLEDGE BASE
    if not client:
        answer = "⚠️ Server configuration error: GOOGLE_API_KEY is missing."
        needs_escalation = True
    elif needs_escalation:
        answer = (
            "I understand this requires personal attention. I have created a support "
            "ticket and connected your request to a human support agent who will reply shortly."
        )
    else:
        prompt = f"""
You are a helpful L1 customer support assistant. Answer the customer's question using ONLY the Company FAQ provided below.
Keep your answer concise, polite, and accurate.
If the answer cannot be found in the Company FAQ, reply with the exact phrase: ESCALATE_TO_HUMAN

Company FAQ:
{pdf_content}

Customer Question:
{user_message}
"""
        try:
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt,
            )
            ai_reply = response.text.strip()

            if "ESCALATE_TO_HUMAN" in ai_reply:
                needs_escalation = True
                answer = (
                    "I couldn't find an exact answer to your question in our policy documents. "
                    "A support ticket has been created, and a human agent will assist you shortly."
                )
            else:
                answer = ai_reply
        except Exception as e:
            print("GEMINI API ERROR:", e)
            needs_escalation = True
            answer = (
                "I'm having trouble processing your request right now. "
                "I've logged a ticket so a human support agent can help you."
            )
    # CREATE SUPPORT TICKET IF ESCALATED
    if needs_escalation:
        create_ticket(user_message, query.chat_id)

    return {
        "answer": answer,
        "confidence": 0.92 if not needs_escalation else 0.45,
        "escalate": needs_escalation,
    }


# ADMIN DASHBOARD
@app.get("/tickets", response_class=HTMLResponse)
def view_tickets():
    tickets = get_tickets()
    total = total_tickets()
    open_count = open_tickets()
    closed_count = closed_tickets()
    resolution_rate = round((closed_count / total * 100), 1) if total > 0 else 0

    rows_html = ""
    for ticket in tickets:
        t_id = html.escape(str(ticket[0]))
        t_query = html.escape(str(ticket[1]))
        t_status = html.escape(str(ticket[2]))
        t_agent = html.escape(str(ticket[3]))
        t_created = html.escape(str(ticket[5]))
        is_open = t_status.upper() == "OPEN"

        badge_html = (
            '<span class="badge badge-open"><span class="dot"></span>OPEN</span>'
            if is_open
            else '<span class="badge badge-closed">CLOSED</span>'
        )

        action_html = (
            f"""
            <div class="action-group">
                <div class="reply-box">
                    <input type="text" id="reply-input-{t_id}" placeholder="Reply to Telegram..." />
                    <button class="btn btn-reply" onclick="sendReply({t_id})">Send</button>
                </div>
                <button class="btn btn-resolve" onclick="resolveTicket({t_id})">✓ Resolve</button>
            </div>
            """
            if is_open
            else '<span class="resolved-text">Resolved</span>'
        )

        rows_html += f"""
        <tr class="ticket-row" data-status="{t_status.lower()}">
            <td class="id-cell">#{t_id}</td>
            <td class="query-cell">{t_query}</td>
            <td>{badge_html}</td>
            <td><span class="agent-pill">👤 {t_agent}</span></td>
            <td>{action_html}</td>
            <td class="time-cell">{t_created}</td>
        </tr>
        """

    empty_state = (
        '<tr><td colspan="6" class="empty-state">No support tickets yet. Escalated Telegram queries will appear here automatically.</td></tr>'
        if not tickets
        else ""
    )

    return f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8" />
        <meta name="viewport" content="width=device-width, initial-scale=1.0" />
        <title>AI Support Console</title>
        <link href="https://googleapis.com" rel="stylesheet">
        <style>
            :root {{
                --bg: #090d16;
                --surface: #111827;
                --surface-hover: #1a2234;
                --border: #1f2937;
                --text: #f3f4f6;
                --muted: #9ca3af;
                --accent: #38bdf8;
                --green: #10b981;
                --amber: #f59e0b;
            }}
            * {{ box-sizing: border-box; margin: 0; padding: 0; }}
            body {{
                background: radial-gradient(circle at top right, #132238 0%, var(--bg) 45%);
                color: var(--text);
                font-family: 'Inter', sans-serif;
                min-height: 100vh;
                padding: 32px 48px;
            }}
            .container {{ max-width: 1280px; margin: 0 auto; }}
            .topbar {{
                display: flex;
                justify-content: space-between;
                align-items: center;
                margin-bottom: 32px;
                padding-bottom: 20px;
                border-bottom: 1px solid var(--border);
            }}
            .brand {{ display: flex; align-items: center; gap: 12px; }}
            .logo {{
                width: 40px; height: 40px;
                background: linear-gradient(135deg, #0284c7, #38bdf8);
                border-radius: 10px;
                display: grid; place-items: center;
                font-weight: 700; font-size: 18px; color: #090d16;
            }}
            .brand h1 {{ font-size: 20px; font-weight: 700; letter-spacing: -0.02em; }}
            .brand p {{ font-size: 13px; color: var(--muted); }}
            .live-pill {{
                display: flex; align-items: center; gap: 8px;
                background: rgba(16, 185, 129, 0.1);
                border: 1px solid rgba(16, 185, 129, 0.3);
                color: var(--green);
                padding: 6px 14px; border-radius: 999px;
                font-size: 13px; font-weight: 500;
            }}
            .pulse {{
                width: 8px; height: 8px; background: var(--green);
                border-radius: 50%; animation: pulse 2s infinite;
            }}
              @keyframes pulse {{
                0% {{ box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.7); }}
                70% {{ box-shadow: 0 0 0 8px rgba(16, 185, 129, 0); }}
                100% {{ box-shadow: 0 0 0 0 rgba(16, 185, 129, 0); }}
            }}
            .stats {{
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
                gap: 20px;
                margin-bottom: 32px;
            }}
            .card {{
                background: var(--surface);
                border: 1px solid var(--border);
                border-radius: 14px;
                padding: 22px;
                transition: transform 0.15s ease, border-color 0.15s ease;
            }}
            .card:hover {{ transform: translateY(-2px); border-color: #374151; }}
            .card-label {{ font-size: 13px; color: var(--muted); font-weight: 500; margin-bottom: 8px; }}
            .card-value {{ font-size: 32px; font-weight: 700; letter-spacing: -0.03em; }}
            .val-accent {{ color: var(--accent); }}
            .val-amber {{ color: var(--amber); }}
            .val-green {{ color: var(--green); }}
            .panel {{
                background: var(--surface);
                border: 1px solid var(--border);
                border-radius: 16px;
                overflow: hidden;
                box-shadow: 0 20px 40px rgba(0,0,0,0.35);
            }}
            .toolbar {{
                display: flex; justify-content: space-between; align-items: center;
                flex-wrap: wrap; gap: 16px;
                padding: 18px 24px;
                border-bottom: 1px solid var(--border);
            }}
            .tabs {{ display: flex; gap: 8px; }}
            .tab {{
                background: transparent; color: var(--muted);
                border: 1px solid transparent;
                padding: 6px 14px; border-radius: 8px;
                font-size: 13px; font-weight: 500; cursor: pointer;
            }}
            .tab.active {{
                background: #1f2937; color: var(--text); border-color: #374151;
            }}
            .search-input {{
                background: #090d16; border: 1px solid var(--border);
                color: var(--text); padding: 8px 14px; border-radius: 8px;
                font-size: 13px; width: 260px; outline: none;
            }}
            .search-input:focus {{ border-color: var(--accent); }}
            table {{ width: 100%; border-collapse: collapse; }}
            th {{
                background: #0d1320; color: var(--muted);
                font-size: 12px; font-weight: 600; text-transform: uppercase;
                letter-spacing: 0.05em; padding: 14px 24px; text-align: left;
                border-bottom: 1px solid var(--border);
            }}
            td {{
                padding: 16px 24px; border-bottom: 1px solid var(--border);
                font-size: 14px; vertical-align: middle;
            }}
            tr:last-child td {{ border-bottom: none; }}
            tr:hover {{ background: var(--surface-hover); }}
            .id-cell {{ font-weight: 600; color: var(--muted); }}
            .query-cell {{ max-width: 320px; line-height: 1.45; font-weight: 500; }}
            .time-cell {{ color: var(--muted); font-size: 13px; white-space: nowrap; }}
            .badge {{
                display: inline-flex; align-items: center; gap: 6px;
                padding: 4px 10px; border-radius: 999px;
                font-size: 12px; font-weight: 600;
            }}
            .badge-open {{
                background: rgba(245, 158, 11, 0.12);
                color: var(--amber);
                border: 1px solid rgba(245, 158, 11, 0.3);
            }}
            .badge-open .dot {{
                width: 6px; height: 6px; border-radius: 50%; background: var(--amber);
            }}
            .badge-closed {{
                background: rgba(156, 163, 175, 0.1);
                color: var(--muted);
                border: 1px solid rgba(156, 163, 175, 0.2);
            }}
            .agent-pill {{
                background: #1f2937; padding: 4px 10px; border-radius: 6px;
                font-size: 13px; color: #d1d5db;
            }}
            .action-group {{ display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }}
            .reply-box {{ display: flex; gap: 6px; }}
            .reply-box input {{
                background: #090d16; border: 1px solid #374151;
                color: var(--text); padding: 6px 10px; border-radius: 6px;
                font-size: 13px; width: 180px; outline: none;
            }}
            .reply-box input:focus {{ border-color: var(--accent); }}
            .btn {{
                border: none; padding: 6px 12px; border-radius: 6px;
                font-size: 13px; font-weight: 600; cursor: pointer;
                transition: opacity 0.15s ease;
            }}
            .btn:hover {{ opacity: 0.88; }}
            .btn-reply {{ background: var(--accent); color: #090d16; }}
            .btn-resolve {{ background: var(--green); color: #090d16; }}
            .resolved-text {{ color: var(--muted); font-size: 13px; font-style: italic; }}
            .empty-state {{ text-align: center; padding: 48px; color: var(--muted); }}
            #toast {{
                position: fixed; bottom: 24px; right: 24px;
                background: #1f2937; border: 1px solid var(--accent);
                color: var(--text); padding: 12px 20px; border-radius: 10px;
                font-size: 14px; display: none; box-shadow: 0 10px 25px rgba(0,0,0,0.4);
            }}
             @keyframes fadeSlideUp {{
                from {{ opacity: 0; transform: translateY(16px); }}
                to {{ opacity: 1; transform: translateY(0); }}
            }}
            @keyframes gradientShift {{
                0%, 100% {{ background-position: 0% 50%; }}
                50% {{ background-position: 100% 50%; }}
            }}
            body {{
                background-size: 160% 160%;
                animation: gradientShift 14s ease infinite;
            }}
            .topbar {{ animation: fadeSlideUp 0.45s ease forwards; }}
            .card {{
                opacity: 0;
                animation: fadeSlideUp 0.5s ease forwards;
            }}
            .card:nth-child(1) {{ animation-delay: 0.05s; }}
            .card:nth-child(2) {{ animation-delay: 0.12s; }}
            .card:nth-child(3) {{ animation-delay: 0.19s; }}
            .card:nth-child(4) {{ animation-delay: 0.26s; }}
            .panel {{
                opacity: 0;
                animation: fadeSlideUp 0.55s ease 0.3s forwards;
            }}
            .ticket-row {{
                transition: background-color 0.2s ease, opacity 0.35s ease, transform 0.35s ease;
            }}
            .ticket-row.resolving {{
                opacity: 0;
                transform: translateX(24px);
            }}
            .btn {{
                transition: transform 0.15s ease, box-shadow 0.15s ease, opacity 0.15s ease;
            }}
            .btn:hover {{
                transform: translateY(-1px);
                box-shadow: 0 4px 12px rgba(56, 189, 248, 0.25);
            }}
            .btn:active {{ transform: scale(0.96); }}
            #toast.show {{
                display: block;
                animation: fadeSlideUp 0.25s ease forwards;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="topbar">
                <div class="brand">
                    <div class="logo">AI</div>
                    <div>
                        <h1>Support Operations Console</h1>
                        <p>Gemini L1 Automation & Human Escalation Queue</p>
                    </div>
                </div>
                <div class="live-pill"><span class="pulse"></span> Bot & API Online</div>
            </div>

            <div class="stats">
                <div class="card">
                    <div class="card-label">Total Escalations</div>
                    <div class="card-value val-accent">{total}</div>
                </div>
                <div class="card">
                    <div class="card-label">Open Queue</div>
                    <div class="card-value val-amber">{open_count}</div>
                </div>
                <div class="card">
                    <div class="card-label">Resolved Tickets</div>
                    <div class="card-value val-green">{closed_count}</div>
                </div>
                <div class="card">
                    <div class="card-label">Resolution Rate</div>
                    <div class="card-value">{resolution_rate}%</div>
                </div>
            </div>

            <div class="panel">
                <div class="toolbar">
                    <div class="tabs">
                        <button class="tab active" onclick="filterTickets('all', this)">All Tickets</button>
                        <button class="tab" onclick="filterTickets('open', this)">Open</button>
                        <button class="tab" onclick="filterTickets('closed', this)">Closed</button>
                    </div>
                    <input type="text" class="search-input" placeholder="Search customer queries..." onkeyup="searchTickets(this.value)" />
                </div>
                <table>
                    <thead>
                        <tr>
                            <th>Ticket</th>
                            <th>Customer Query</th>
                            <th>Status</th>
                            <th>Assigned To</th>
                            <th>Quick Actions</th>
                            <th>Created At</th>
                        </tr>
                    </thead>
                    <tbody>
                        {rows_html}
                        {empty_state}
                    </tbody>
                </table>
            </div>
        </div>
        <div id="toast"></div>

        <script>
            function showToast(msg) {{
                const t = document.getElementById('toast');
                t.textContent = msg;
                t.classList.add('show');
                setTimeout(() => {{ t.classList.remove('show'); }}, 3000);
            }}

            async function sendReply(id) {{
                const input = document.getElementById(`reply-input-${{id}}`);
                const msg = input.value.trim();
                if (!msg) return showToast('Please enter a reply message first.');
                const res = await fetch(`/reply/${{id}}?message=${{encodeURIComponent(msg)}}`);
                const data = await res.json();
                if (data.error) {{
                    showToast('Error: ' + data.error);
                }} else {{
                    input.value = '';
                    showToast(`Reply sent to Telegram for Ticket #${{id}}`);
                }}
            }}

            async function resolveTicket(id) {{
                const row = document.getElementById(`reply-input-${{id}}`)?.closest('tr');
                if (row) row.classList.add('resolving');
                await fetch(`/close/${{id}}`);
                showToast(`Ticket #${{id}} marked as resolved`);
                setTimeout(() => location.reload(), 450);
            }}

            function filterTickets(status, btn) {{
                document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
                btn.classList.add('active');
                document.querySelectorAll('.ticket-row').forEach(row => {{
                    row.style.display = (status === 'all' || row.dataset.status === status) ? '' : 'none';
                }});
            }}

            function searchTickets(query) {{
                const q = query.toLowerCase();
                document.querySelectorAll('.ticket-row').forEach(row => {{
                    const text = row.querySelector('.query-cell').textContent.toLowerCase();
                    row.style.display = text.includes(q) ? '' : 'none';
                }});
            }}

            document.querySelectorAll('.card-value').forEach(el => {{
                const raw = el.textContent.trim();
                const isPercent = raw.endsWith('%');
                const target = parseFloat(raw);
                if (isNaN(target) || target === 0) return;
                let current = 0;
                const steps = 24;
                const increment = target / steps;
                const timer = setInterval(() => {{
                    current += increment;
                    if (current >= target) {{
                        el.textContent = raw;
                        clearInterval(timer);
                    }} else {{
                        el.textContent = isPercent ? current.toFixed(1) + '%' : Math.round(current);
                    }}
                }}, 20);
            }});
        </script>
    </body>
    </html>
    """


@app.get("/close/{ticket_id}")
def close(ticket_id: int):
    close_ticket(ticket_id)
    return {"message": f"Ticket {ticket_id} closed"}


@app.get("/reply/{ticket_id}")
def human_reply(ticket_id: int, message: str):
    chat_id = get_chat_id(ticket_id)
    if not chat_id:
        return {"error": "Chat ID not found"}

    telegram_url = f"https://telegram.org{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": f"👨‍💼 HUMAN SUPPORT:\n\n{message}",
    }
    response = requests.post(telegram_url, json=payload)
    return {
        "message": "Reply sent successfully",
        "telegram_response": response.json(),
    }