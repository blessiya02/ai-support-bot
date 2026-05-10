from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    ContextTypes,
    MessageHandler,
    filters
)

import requests

BOT_TOKEN = "8464630951:AAFmM00Xi-oNn3z6bZMgm5TTyUVzFIFbbpo"

BACKEND_URL = "http://127.0.0.1:8000/chat"

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):

    user_message = update.message.text

    response = requests.post(
        BACKEND_URL,
        json={"message": user_message}
    )

    data = response.json()

    reply = f"🤖 {data['answer']}\\n\\n"

    reply += f"Confidence: {data['confidence']}"

    if data['escalate']:
        reply += "\\n\\n⚠ Escalated to human support"

    await update.message.reply_text(reply)

app = ApplicationBuilder().token(BOT_TOKEN).build()

app.add_handler(
    MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message)
)

print("Telegram bot is running...")

app.run_polling()