from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    ContextTypes,
    MessageHandler,
    filters
)

import requests

# BOT CONFIG

BOT_TOKEN = "8464630951:AAFmM00Xi-oNn3z6bZMgm5TTyUVzFIFbbpo"

BACKEND_URL = "http://127.0.0.1:8000/chat"

# STORE ACTIVE USERS

user_sessions = {}


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):

    user_message = update.message.text

    chat_id = str(update.effective_chat.id)

    username = update.effective_user.first_name

    # STORE USER SESSION

    user_sessions[chat_id] = {
        "username": username
    }

    # SEND TO BACKEND

    response = requests.post(

        BACKEND_URL,

        json={
            "message": user_message,
            "chat_id": chat_id
        }

    )

    data = response.json()

    # BUILD REPLY

    reply = f"🤖 {data['answer']}\n\n"

    reply += f"Confidence: {data['confidence']}"

    # HUMAN ESCALATION

    if data["escalate"] and "currently being handled" not in data["answer"]:

        reply += "\n\n⚠ Escalated to Human Support"

        reply += "\n👨‍💼 A support agent will continue this conversation shortly."

    # SEND MESSAGE

    await update.message.reply_text(reply)


# CREATE APP

app = ApplicationBuilder().token(BOT_TOKEN).build()

# HANDLER

app.add_handler(

    MessageHandler(
        filters.TEXT & ~filters.COMMAND,
        handle_message
    )

)

print("Telegram bot is running...")

# START BOT

app.run_polling()