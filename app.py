import os
import sqlite3
import subprocess
import webbrowser
from pathlib import Path
from urllib.parse import urlparse

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request
from google import genai
from google.genai import types

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

app = Flask(__name__)
DB_PATH = BASE_DIR / "jarvis_memory.db"
MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

SYSTEM_INSTRUCTION = """
You are JARVIS, a helpful desktop AI assistant.
Speak naturally and clearly. Match the user's language: Hindi input gets Hindi,
English input gets English, and Hinglish input gets Hinglish.
Be concise unless the user asks for detail. Never claim you performed a computer
action unless the application confirms it. You cannot see the user's screen or
control the computer unless a separate approved action is invoked.
For risky, destructive, financial, account, or external actions, explain the
risk and ask the user to handle/confirm them. Do not request passwords or API keys.
"""

def db():
    con = sqlite3.connect(DB_PATH)
    con.execute("""CREATE TABLE IF NOT EXISTS messages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        role TEXT NOT NULL,
        content TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )""")
    return con

def save_message(role, content):
    with db() as con:
        con.execute("INSERT INTO messages(role, content) VALUES (?, ?)", (role, content))

def recent_history(limit=16):
    with db() as con:
        rows = con.execute(
            "SELECT role, content FROM messages ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
    return list(reversed(rows))

@app.get("/")
def home():
    return render_template("index.html")

@app.get("/api/status")
def status():
    return jsonify({
        "ready": bool(os.getenv("GEMINI_API_KEY")),
        "model": MODEL,
        "memory": DB_PATH.exists()
    })

@app.post("/api/chat")
def chat():
    data = request.get_json(silent=True) or {}
    message = (data.get("message") or "").strip()
    if not message:
        return jsonify({"error": "Please enter a message."}), 400
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return jsonify({"error": "Gemini API key missing. Add it to the .env file and restart JARVIS."}), 503
    try:
        client = genai.Client(api_key=api_key)
        contents = []
        for role, content in recent_history():
            contents.append(types.Content(
                role="user" if role == "user" else "model",
                parts=[types.Part(text=content)]
            ))
        contents.append(types.Content(role="user", parts=[types.Part(text=message)]))
        response = client.models.generate_content(
            model=MODEL,
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION,
                temperature=0.7,
                max_output_tokens=1200
            )
        )
        answer = (response.text or "").strip() or "I couldn't generate a response. Please try again."
        save_message("user", message)
        save_message("assistant", answer)
        return jsonify({"reply": answer})
    except Exception as exc:
        # Keep server details out of the browser; full details remain in the terminal.
        app.logger.exception("Gemini request failed")
        return jsonify({"error": "AI request failed. Check your API key, internet connection, model access, and terminal log."}), 502

@app.post("/api/action")
def action():
    data = request.get_json(silent=True) or {}
    name = data.get("name")
    try:
        if name == "notepad":
            subprocess.Popen(["notepad.exe"])
            return jsonify({"success": True, "message": "Notepad opened."})
        if name == "calculator":
            subprocess.Popen(["calc.exe"])
            return jsonify({"success": True, "message": "Calculator opened."})
        if name == "explorer":
            subprocess.Popen(["explorer.exe"])
            return jsonify({"success": True, "message": "File Explorer opened."})
        if name == "youtube":
            webbrowser.open("https://www.youtube.com")
            return jsonify({"success": True, "message": "YouTube opened in your browser."})
        if name == "google":
            webbrowser.open("https://www.google.com")
            return jsonify({"success": True, "message": "Google opened in your browser."})
        return jsonify({"error": "That action is not on JARVIS's approved list."}), 400
    except Exception:
        app.logger.exception("Desktop action failed")
        return jsonify({"error": "The action could not be completed on this computer."}), 500

@app.post("/api/clear-memory")
def clear_memory():
    with db() as con:
        con.execute("DELETE FROM messages")
    return jsonify({"success": True, "message": "Conversation memory cleared."})

if __name__ == "__main__":
    print("\\nJARVIS V2 starting: http://127.0.0.1:5000\\n")
    app.run(host="127.0.0.1", port=5000, debug=False)
