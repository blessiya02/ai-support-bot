import os
from dotenv import load_dotenv
import google.generativeai as genai

# Load .env file
load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY")

if not api_key:
    print("❌ GOOGLE_API_KEY not found in .env")
    exit()

print("✅ API Key found.")

# Configure Gemini
genai.configure(api_key=api_key)

try:
    model = genai.GenerativeModel("gemini-1.5-flash")

    response = model.generate_content(
        "Hello! Reply in one sentence."
    )

    print("\n✅ Gemini Response:")
    print(response.text)

except Exception as e:
    print("\n❌ Error:")
    print(e)