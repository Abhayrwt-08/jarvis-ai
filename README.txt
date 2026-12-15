# JARVIS AI V2 (Windows)

## Included
- Gemini-powered chat (API key stays on the local Python server)
- Browser microphone input and speech output (voice availability depends on Chrome/Edge and installed voices)
- SQLite conversation history stored locally in `jarvis_memory.db`
- Confirmation before approved actions: Notepad, Calculator, File Explorer, YouTube, Google
- Futuristic responsive dashboard

## Setup
1. Install Python 3.11 or newer.
2. Extract this folder.
3. Open the `JARVIS_AI_V2` folder in VS Code.
4. Open Terminal in this folder and run:
   `py -m venv .venv`
   `.\.venv\Scripts\Activate.ps1`
   `pip install -r requirements.txt`
5. Rename `.env.example` to `.env`.
6. Open `.env` and paste your Gemini API key after `GEMINI_API_KEY=`.
   Do not paste the key into the HTML or share it with anyone.
7. Start:
   `py app.py`
8. Open `http://127.0.0.1:5000` in Chrome or Edge and allow microphone access.

## Notes and limitations
- This is a local starter application, not a movie-level autonomous assistant.
- The Gemini model name can be changed in `.env` if your API account does not offer the default model.
- Voice recognition depends on browser support and may use the browser's speech service.
- The voice selected for speech output depends on voices installed in Windows/browser. A female voice cannot be guaranteed on every system.
- The desktop action endpoint only supports the five fixed actions listed above. It does not execute arbitrary terminal commands or modify/delete files.
- Camera vision, always-on wake word, live web search, richer memory controls, and mobile support are not implemented in this version yet.
- Keep the server bound to 127.0.0.1. Do not expose it to the public internet.
