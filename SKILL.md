markdown
---
name: ai-support-bot
description: Deploy and run an AI-driven customer support automation system using FastAPI, Telegram Bot API, Google Gemini, SQLite, and PDF FAQ knowledge retrieval with a live admin escalation dashboard.
---

# AI Customer Support Workflow Automation Skill

Use this skill when the user wants to set up, customize, or run an automated Tier-1 customer support bot on Telegram backed by a PDF knowledge base, Google Gemini AI, and a human-escalation ticket dashboard.

## Project Structure

- `backend/app.py` — FastAPI server handling `/chat` AI responses, escalation logic, and the `/tickets` HTML Support Operations Console.
- `backend/pdf_reader.py` — Extracts text from `backend/knowledge_base/company_faq.pdf`.
- `backend/tickets.py` — SQLite database layer (`support.db`) managing ticket creation, status tracking (`OPEN`/`CLOSED`), and chat ID mapping.
- `backend/knowledge_base/company_faq.pdf` — The source policy/FAQ document used to ground AI answers.
- `telegram_bot/bot.py` — Telegram bot listener that forwards customer messages to the FastAPI backend.

## Setup & Execution Instructions

When helping a user configure and launch this project, follow these steps in order:

### 1. Environment & Dependencies
1. Create and activate a Python virtual environment inside the project root:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
2. Install required packages:
   ```bash
   pip install -r requirements.txt
   ```

### 2. Configure Credentials (`.env`)
Ask the user for their **Telegram Bot Token** (from `@BotFather`) and **Google Gemini API Key** (from Google AI Studio), then create a `.env` file in the project root and `backend/`:
```env
BOT_TOKEN=your_telegram_bot_token_here
GOOGLE_API_KEY=your_google_gemini_api_key_here
```

### 3. Customize the Knowledge Base
- Instruct the user to replace or edit `backend/knowledge_base/company_faq.pdf` with their own company's FAQ or policy PDF before starting the server.

### 4. Start the Services
Run the backend server and the Telegram bot in two separate terminals:

**Terminal 1 — Start FastAPI Backend & Admin Dashboard:**
```bash
cd backend
uvicorn app:app --reload
```
- API Docs: `http://127.0.0`
- Support Operations Console: `http://127.0.0`

**Terminal 2 — Start Telegram Bot:**
```bash
cd telegram_bot
python bot.py
```

## Escalation & Human Handoff Workflow
- Queries covered in `company_faq.pdf` are answered automatically by Gemini (`gemini-3.5-flash-lite`).
- Queries containing escalation triggers (`manager`, `angry`, `complaint`, `human`, `charged twice`, `agent`) or questions outside the PDF automatically create an `OPEN` ticket in SQLite.
- Human agents can view tickets at `http://127.0.0`, send replies back to the customer's Telegram chat directly from the console, and resolve tickets with one click.