# AI Customer Support Workflow Automation System

An AI-driven customer support workflow automation platform built using FastAPI, Telegram Bot API, SQLite, and PDF-based knowledge retrieval.

This project simulates a real-world customer support system with:
- automated L1 support handling
- escalation workflows
- ticket management
- admin dashboard
- PDF knowledge base support

---

# Features

## AI Support Bot
- Handles customer support queries
- Provides automated responses
- Supports FAQ-style interactions

## PDF Knowledge Base
- Reads company FAQ documents
- Retrieves policy-based answers
- Simulates document-trained support systems

## Escalation Engine
Automatically escalates:
- complaints
- refund issues
- angry customers
- human support requests

## Ticket Management System
- Stores escalated tickets in SQLite database
- Tracks OPEN/CLOSED ticket status
- Includes timestamps

## Admin Dashboard
- View support tickets
- Resolve tickets
- Dashboard analytics cards
- Open/Closed ticket monitoring

---

# Tech Stack

- Python
- FastAPI
- Telegram Bot API
- SQLite
- HTML/CSS
- Pypdf

---

# Workflow Architecture

Telegram User
↓
Telegram Bot
↓
FastAPI Backend
↓
PDF Knowledge Base
↓
Escalation Logic
↓
SQLite Database
↓
Admin Dashboard

---

# Dashboard Preview

![Dashboard](screenshots/dashboard.png)

---

# Telegram Bot Preview

![Telegram Bot](screenshots/telegram.png)
---

# Architecture Diagram

![Architecture](screenshots/architecture.png)
---

# Project Structure

```
AI-SUPPORT-BOT/
│
├── backend/
│   ├── app.py
│   ├── tickets.py
│   ├── pdf_reader.py
│   ├── knowledge_base/
│   │      └── company_faq.pdf
│
├── telegram_bot/
│   └── bot.py
│
├── requirements.txt
├── README.md
└── .gitignore
```