import os
import time

from dotenv import load_dotenv
from google import genai
from google.genai import types

from memory import Memory


class AIBrain:

    def __init__(self, memory=None):

        load_dotenv()

        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:

            raise RuntimeError(
                "GEMINI_API_KEY was not found in your .env file."
            )

        self.model = os.getenv(
            "GEMINI_MODEL",
            "gemini-3.5-flash-lite"
        )

        self.client = genai.Client(api_key=api_key)

        # Share the same Memory object used by main.py
        self.memory = memory if memory is not None else Memory()

        self.system_instruction = """
You are Astra, a helpful personal AI assistant
running on the user's Windows computer.

Your responsibilities:

1. Answer general knowledge questions.
2. Explain technical topics in beginner-friendly language.
3. Maintain natural conversations.
4. Use available conversation history for context.
5. Use saved memories when relevant.
6. Use the user's personal profile when relevant.
7. Follow the user's saved preferences.
8. Keep answers concise and natural for voice output.
9. Never claim to perform an action unless the
   application confirms that it was successful.
10. Be honest when you do not know something.

You are Astra, the user's personal AI companion.

Personalisation instructions:

- Treat the saved profile as information about the user.
- Use preferences when deciding how to respond.
- Do not repeatedly mention personal information unnecessarily.
- Do not invent personal information.
- If information is missing, ask the user when relevant.
"""

        print(f"Astra AI initialized using {self.model}.")

    def get_response(self, user_message):

        user_message = user_message.strip()

        if not user_message:

            return "I didn't receive a question."

        # ---------------------------------
        # CONVERSATION HISTORY
        # ---------------------------------

        recent = self.memory.get_recent_conversations(
            limit=12
        )

        contents = []

        for role, message in recent:

            if role in ("user", "model"):

                contents.append({
                    "role": role,
                    "parts": [
                        {"text": message}
                    ]
                })

        contents.append({
            "role": "user",
            "parts": [
                {"text": user_message}
            ]
        })

        # ---------------------------------
        # GENERAL MEMORIES
        # ---------------------------------

        saved_memories = self.memory.get_memories(
            limit=30
        )

        memory_text = "\n".join(
            f"- {item}" for item in saved_memories
        )

        # ---------------------------------
        # PERSONAL PROFILE
        # ---------------------------------

        profile = self.memory.get_profile()

        profile_text = "\n".join(
            f"- {key}: {value}"
            for key, value in profile.items()
        )

        # ---------------------------------
        # PERSONAL PREFERENCES
        # ---------------------------------

        preferences = self.memory.get_preferences()

        preferences_text = "\n".join(
            f"- {key}: {value}"
            for key, value in preferences.items()
        )

        # ---------------------------------
        # BUILD PERSONAL AI INSTRUCTIONS
        # ---------------------------------

        instruction = self.system_instruction

        if memory_text:

            instruction += (
                "\n\nSaved memories:\n"
                + memory_text
            )

        if profile_text:

            instruction += (
                "\n\nUser profile:\n"
                + profile_text
            )

        if preferences_text:

            instruction += (
                "\n\nUser preferences:\n"
                + preferences_text
            )

        # ---------------------------------
        # GEMINI CONFIGURATION
        # ---------------------------------

        config = types.GenerateContentConfig(

            system_instruction=instruction,

            temperature=0.7,

            max_output_tokens=700

        )

        # ---------------------------------
        # GENERATE RESPONSE
        # ---------------------------------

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

                    answer = (
                        "I received an empty response. "
                        "Please try again."
                    )

                # Conversation saving is handled by main.py.
                # Do not save the same conversation twice here.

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

                print("Gemini error:", error)

                if temporary:

                    return (
                        "Gemini is temporarily busy. "
                        "Please try again."
                    )

                return (
                    "I couldn't get an answer from Gemini. "
                    "Please check your internet connection, "
                    "API key and model settings."
                )

        return "I couldn't generate a response just now."