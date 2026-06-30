import os
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()

genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

model = genai.GenerativeModel("gemini-1.5-flash")


def ask_gemini(user_message, knowledge_base=""):
    """
    Generate a response using Gemini.
    """

    prompt = f"""
You are an AI customer support assistant.

Use the following company knowledge if relevant:

{knowledge_base}

Customer Question:
{user_message}

Rules:
- Be polite and professional.
- Give short and clear answers.
- If you don't know the answer, say so instead of making it up.
"""

    try:
        response = model.generate_content(prompt)
        return response.text.strip()

    except Exception as e:
        return f"Error: {e}"