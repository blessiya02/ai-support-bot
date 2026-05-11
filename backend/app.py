from fastapi import FastAPI
from pydantic import BaseModel

from tickets import (
    create_ticket,
    get_tickets,
    close_ticket,
    total_tickets,
    open_tickets,
    closed_tickets,
    get_chat_id,
    has_open_ticket
)

from fastapi.responses import HTMLResponse

from pdf_reader import load_pdf_text

from dotenv import load_dotenv

import requests
import os

# LOAD ENV VARIABLES

load_dotenv()

# API KEYS

BOT_TOKEN = os.getenv("BOT_TOKEN")

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

# FASTAPI APP

app = FastAPI()

# LOAD PDF KNOWLEDGE BASE

pdf_content = load_pdf_text(
    "knowledge_base/company_faq.pdf"
)


class Query(BaseModel):

    message: str

    chat_id: str


@app.get("/")
def home():

    return {
        "message": "AI Support Bot Running"
    }


@app.post("/chat")
def chat(query: Query):

    user_message = query.message.lower()

    # CHECK HUMAN SUPPORT MODE

    existing_ticket = has_open_ticket(
        query.chat_id
    )

    if existing_ticket:

        return {

            "answer":
            (
                "👨‍💼 Your issue is currently "
                "being handled by a human support agent.\n\n"
                "Please wait for further assistance."
            ),

            "confidence": 1.0,

            "escalate": True
        }

    # AI RESPONSES

    if "password" in user_message:

        answer = (
            "You can reset your password using "
            "the Forgot Password option on the login page."
        )

    elif "pricing" in user_message:

        answer = (
            "We offer Basic, Pro, and Enterprise pricing plans."
        )

    elif "refund" in user_message:

        answer = (
            "Refunds are available within 7 days of purchase."
        )

    elif "subscription" in user_message:

        answer = (
            "You can upgrade your subscription "
            "from your dashboard settings."
        )

    else:

        if (
            "refund" in user_message and
            "refund" in pdf_content
        ):

            answer = (
                "According to company policy, "
                "refunds are available within 7 days of purchase."
            )

        elif (
            "subscription" in user_message and
            "subscription" in pdf_content
        ):

            answer = (
                "Subscription upgrades can be managed "
                "through dashboard settings."
            )

        elif (
            "support" in user_message and
            "support" in pdf_content
        ):

            answer = (
                "Support is available Monday to Friday "
                "from 9 AM to 6 PM."
            )

        else:

            answer = """
I'm unable to fully resolve this issue automatically.

Would you like me to connect you with a human support assistant?

A support ticket has been created and a human agent will continue the conversation shortly.
"""

    # ESCALATION LOGIC

    escalate = False

    escalation_keywords = [
        "manager",
        "refund",
        "angry",
        "complaint",
        "human",
        "charged twice"
    ]

    if any(
        word in user_message
        for word in escalation_keywords
    ):

        escalate = True

    if "unable to fully resolve" in answer.lower():

        escalate = True

    # CREATE SUPPORT TICKET

    if escalate:

        create_ticket(
            user_message,
            query.chat_id
        )

    return {

        "answer": answer,

        "confidence": (
            0.92 if not escalate else 0.45
        ),

        "escalate": escalate
    }


# DASHBOARD

@app.get("/tickets", response_class=HTMLResponse)
def view_tickets():

    tickets = get_tickets()

    total = total_tickets()

    open_count = open_tickets()

    closed_count = closed_tickets()

    html = f"""

    <html>

    <head>

        <title>Support Dashboard</title>

        <style>

            body {{
                background-color: #0f172a;
                color: white;
                font-family: Arial;
                padding: 40px;
            }}

            h1 {{
                color: #38bdf8;
            }}

            table {{
                width: 100%;
                border-collapse: collapse;
                margin-top: 20px;
                background: #1e293b;
            }}

            th, td {{
                padding: 15px;
                border-bottom: 1px solid #334155;
                text-align: left;
            }}

            th {{
                background-color: #0284c7;
            }}

            tr:hover {{
                background-color: #334155;
            }}

            .open {{
                color: #22c55e;
                font-weight: bold;
            }}

            .closed {{
                color: #94a3b8;
                font-weight: bold;
            }}

            .agent {{
                color: #38bdf8;
                font-weight: bold;
            }}

            button {{
                background-color: #22c55e;
                color: white;
                border: none;
                padding: 8px 14px;
                border-radius: 6px;
                cursor: pointer;
            }}

            button:hover {{
                background-color: #16a34a;
            }}

            .stats {{
                display: flex;
                gap: 20px;
                margin: 20px 0;
            }}

            .card {{
                background: #1e293b;
                padding: 20px;
                border-radius: 12px;
                width: 220px;
                box-shadow: 0 0 10px rgba(0,0,0,0.3);
            }}

            .card h2 {{
                margin: 0;
                color: #38bdf8;
            }}

            .card p {{
                font-size: 32px;
                font-weight: bold;
            }}

        </style>

    </head>

    <body>

        <h1>AI Customer Support Dashboard</h1>

        <div class="stats">

            <div class="card">
                <h2>Total Tickets</h2>
                <p>{total}</p>
            </div>

            <div class="card">
                <h2>Open Tickets</h2>
                <p>{open_count}</p>
            </div>

            <div class="card">
                <h2>Closed Tickets</h2>
                <p>{closed_count}</p>
            </div>

        </div>

        <table>

            <tr>

                <th>ID</th>

                <th>Customer Query</th>

                <th>Status</th>

                <th>Assigned To</th>

                <th>Action</th>

                <th>Created At</th>

            </tr>
    """

    for ticket in tickets:

        html += f"""

        <tr>

            <td>{ticket[0]}</td>

            <td>{ticket[1]}</td>

            <td class='{ticket[2].lower()}'>
                {ticket[2]}
            </td>

            <td class='agent'>
                {ticket[3]}
            </td>

            <td>

                <a href="/close/{ticket[0]}">
                    <button>Resolve</button>
                </a>

            </td>

            <td>
                {ticket[5]}
            </td>

        </tr>

        """

    html += """

        </table>

    </body>

    </html>

    """

    return html


# CLOSE TICKET

@app.get("/close/{ticket_id}")
def close(ticket_id: int):

    close_ticket(ticket_id)

    return {

        "message": f"Ticket {ticket_id} closed"
    }


# HUMAN SUPPORT REPLY SYSTEM

@app.get("/reply/{ticket_id}")
def human_reply(ticket_id: int, message: str):

    chat_id = get_chat_id(ticket_id)

    if not chat_id:

        return {

            "error": "Chat ID not found"
        }

    telegram_url = (
        f"https://api.telegram.org/bot"
        f"{BOT_TOKEN}/sendMessage"
    )

    payload = {

        "chat_id": chat_id,

        "text":
        f"👨‍💼 HUMAN SUPPORT:\n\n{message}"
    }

    response = requests.post(
        telegram_url,
        json=payload
    )

    return {

        "message": "Reply sent successfully",

        "telegram_response": response.json()
    }