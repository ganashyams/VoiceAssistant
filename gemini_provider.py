import os
import time

from dotenv import load_dotenv
from google import genai
from google.genai import types

from ai_provider import AIProvider


class GeminiProvider(AIProvider):

    def __init__(self):

        load_dotenv()

        self.api_key = os.getenv("GEMINI_API_KEY")

        self.model = os.getenv(
            "GEMINI_MODEL",
            "gemini-3.5-flash-lite"
        )

        self.client = None

        if self.api_key:

            try:

                self.client = genai.Client(
                    api_key=self.api_key
                )

                print(
                    f"Gemini provider initialized: {self.model}"
                )

            except Exception as error:

                print("Gemini initialization error:", error)

        else:

            print("Gemini API key not configured.")

    def is_available(self):

        return self.client is not None

    def generate(self, messages, system_instruction):

        if not self.is_available():

            raise RuntimeError(
                "Gemini provider is not available."
            )

        contents = []

        for role, message in messages:

            if role not in ("user", "model"):
                continue

            contents.append({

                "role": role,

                "parts": [
                    {"text": message}
                ]

            })

        config = types.GenerateContentConfig(

            system_instruction=system_instruction,

            temperature=0.7,

            max_output_tokens=700

        )

        for attempt, delay in enumerate((0, 2, 4)):

            try:

                if delay:
                    time.sleep(delay)

                response = self.client.models.generate_content(

                    model=self.model,

                    contents=contents,

                    config=config

                )

                answer = (response.text or "").strip()

                if not answer:

                    return "I received an empty response."

                return answer

            except Exception as error:

                error_text = str(error)

                temporary = any(

                    code in error_text

                    for code in (

                        "429",
                        "500",
                        "502",
                        "503",
                        "504",
                        "RESOURCE_EXHAUSTED",
                        "UNAVAILABLE",
                        "INTERNAL"

                    )

                )

                if temporary and attempt < 2:

                    continue

                print("Gemini generation error:", error)

                if temporary:

                    return (
                        "Gemini is temporarily busy. "
                        "Please try again."
                    )

                return (
                    "I couldn't get a response from Gemini. "
                    "Please check your connection and API settings."
                )

        return "I couldn't generate a response."