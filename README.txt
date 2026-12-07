ASTRA VERSION 1.0 FOUNDATION
============================

This package adds the first integrated foundation for Astra.

FILES
-----
main.py       Main voice assistant loop.
ai_brain.py   Gemini connection, assistant instructions, conversation context.
memory.py     SQLite conversation history and saved facts.
actions.py    Predefined Windows app launching and Google search opening.
test_ai.py    Text-only Gemini test.
.gitignore    Keeps API keys, virtual environment and local database out of Git.

IMPORTANT
---------
This package expects your existing working files:
    speech.py
    speech_to_text.py
It does not replace or modify those files.

It also expects your existing .env file to contain:
    GEMINI_API_KEY=your_actual_key

Optional model setting in .env:
    GEMINI_MODEL=gemini-3.5-flash-lite

Do not share your API key with anyone or commit the .env file.

INSTALL / UPDATE
----------------
Open PowerShell in:
    E:\projects\voice_assistant

Activate your environment:
    .\venv\Scripts\Activate.ps1

Install required packages if missing:
    pip install google-genai python-dotenv

Copy the files from this ZIP into the project folder:
    E:\projects\voice_assistant

When Windows asks whether to replace .gitignore, choose replace only if
you want the included version. It keeps .env and venv ignored and adds
*.db so the local memory database is not committed.

TEST
----
First test Gemini without voice:
    python test_ai.py

If that works, test the complete assistant:
    python main.py

VOICE COMMANDS
--------------
"Remember that I prefer short answers."
"What do you remember about me?"
"Open Notepad."
"Open Calculator."
"Open File Explorer."
"Open VS Code."
"Open Chrome."
"Search the web for Python tutorials."
"Exit."

LIMITATIONS IN VERSION 1.0
--------------------------
- Web search opens Google results in your browser; Astra does not yet read
  or summarize those results.
- App launching is limited to the predefined allowlist in actions.py.
- Memory is stored locally in assistant_memory.db.
- This version does not yet include a wake word, offline AI, or unrestricted
  computer control.

TROUBLESHOOTING
---------------
If Gemini reports a temporary busy / unavailable error, try again later.
If the model is unavailable for your API key or account, check the model
name and availability in Google AI Studio.
If speech recognition or TTS worked before, keep your existing
speech.py and speech_to_text.py unchanged.
