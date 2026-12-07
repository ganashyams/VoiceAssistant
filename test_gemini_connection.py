import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

MODEL_NAME = "gemini-3.5-flash-lite"


if not API_KEY:
    raise ValueError("Gemini API key not found!")


print("Initializing Gemini...")

client = genai.Client(api_key=API_KEY)

print(f"Testing model: {MODEL_NAME}")
print("Sending request...\n")


try:

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents="Explain the difference between Python and Java in simple language."
    )

    print("SUCCESS! Gemini responded:\n")

    print(response.text)

except Exception as error:

    print("\nGemini API Error:")
    print(type(error).__name__)
    print(error)