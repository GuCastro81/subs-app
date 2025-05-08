# 🧠 Subs App – AI-Powered Subtitle Platform

A professional, AI-enhanced subtitle processing tool built in Python.  
Inspired by platforms like Maestra and Rev, it lets users upload media files, transcribe audio using Whisper, format subtitles with Netflix-style rules, translate into multiple languages, and export to `.srt`, `.ass`, and more — all with editable control over style and layout.

---

## 🚀 Features

- 🎙 Transcription via OpenAI Whisper API
- 🎞 Audio extraction from video (.mp4, .mov, etc.)
- 💬 Subtitle formatting (line breaks, CPS limits, punctuation)
- 🌍 Translation into Portuguese, French, Spanish
- 📐 Netflix-style formatting with `.srt` and `.ass` export
- 🖋 Editable styles: font, size, color, top/bottom alignment (via `.ass`)
- 📦 Modular architecture (transcribe → format → translate → export)

---

## 📁 Folder Structure

subs-app/
├── Media/ # Uploaded + processed files
├── editable_subs/ # Editable subtitle memory in .json
├── config/ # Subtitle styling settings
├── transcribe.py # Transcribe and generate raw .srt
├── format_srt.py # Clean + format subtitles (timing, line breaks)
├── format_translated.py # Apply formatting after translation
├── translate.py # Translate .srt into other languages
├── export_ass.py # Export styled .ass with screen placement
├── requirements.txt # Python dependencies
├── .env # API keys (ignored by Git)
├── .gitignore # Git ignore rules
└── README.md # This file

yaml
Copy
Edit

---

## 🛠 How to Run

1. Clone the repo:
   ```bash
   git clone https://github.com/yourusername/subs-app.git
   cd subs-app
   Create and activate a virtual environment:
   ```

bash
Copy
Edit
python3 -m venv venv
source venv/bin/activate
Install dependencies:

bash
Copy
Edit
pip install -r requirements.txt
Add your API key to .env:

env
Copy
Edit
OPENAI_API_KEY=sk-xxxxxxx
Run transcribe.py to get started.

💡 Coming Soon
Web-based editor with real-time preview

Speaker identification

Auto text styling by sentiment

Subtitle draft saving + user accounts

📄 License
MIT License

yaml
Copy
Edit

---

## ✅ `requirements.txt` (starter)

Paste this into your `requirements.txt` file:

openai
moviepy
python-dotenv
whisper
torch
torchaudio

pgsql
Copy
Edit

(You can later update it using `pip freeze > requirements.txt` once you’ve installed all the actual packages in your `venv`.)

---

Let me know when you're ready for the next step:  
✅ building the editable JSON subtitle format and exporting `.ass` with style + position
