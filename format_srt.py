import os
import json
import re
from datetime import timedelta

# === Parameters ===
MAX_LINE_LENGTH = 42
MAX_LINES = 2
MAX_CPS = 17  # Netflix-style max CPS
MEDIA_FOLDER = "Media"
EDITABLE_FOLDER = "editable_subs"
INPUT_JSON = os.path.join(MEDIA_FOLDER, "segments.json")
OUTPUT_SRT = os.path.join(MEDIA_FOLDER, "output-formatted.srt")
OUTPUT_EDITABLE_JSON = os.path.join(EDITABLE_FOLDER, "output.json")

# Ensure editable_subs exists
os.makedirs(EDITABLE_FOLDER, exist_ok=True)

# === Helpers ===
def format_timestamp(seconds):
    td = timedelta(seconds=seconds)
    hours, remainder = divmod(td.seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    millis = int(td.microseconds / 1000)
    return f"{hours:02}:{minutes:02}:{seconds:02},{millis:03}"

def calculate_cps(text, start, end):
    duration = end - start
    return len(text.replace("\n", "")) / duration if duration > 0 else 0

def smart_line_break(text):
    words = text.split()
    lines = []
    current = ""
    for word in words:
        if len(current + " " + word) <= MAX_LINE_LENGTH:
            current = (current + " " + word).strip()
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)

    if len(lines) > MAX_LINES:
        flat = " ".join(lines)
        split = re.split(r'(?<=[.,!?])\s+|(?=\b(?:and|but|or|so|porque|mais|mas)\b)', flat)
        segments = []
        temp = ""
        for chunk in split:
            if len(temp + chunk) <= MAX_LINE_LENGTH:
                temp += chunk
            else:
                segments.append(temp.strip())
                temp = chunk
        if temp:
            segments.append(temp.strip())
        return "\n".join(segments[:MAX_LINES])
    return "\n".join(lines[:MAX_LINES])

# === Load raw segments ===
with open(INPUT_JSON, "r", encoding="utf-8") as f:
    segments = json.load(f)

# === Process and format ===
formatted_blocks = []
editable_subs = []

for idx, seg in enumerate(segments, 1):
    text = seg["text"].strip()
    start = seg["start"]
    end = seg["end"]

    if text == "" or (end - start) < 0.5:
        continue

    formatted = smart_line_break(text)
    cps = calculate_cps(formatted, start, end)

    # === Add to .srt
    block = f"{idx}\n{format_timestamp(start)} --> {format_timestamp(end)}\n{formatted}\n"
    formatted_blocks.append(block)

    # === Add to editable JSON
    editable_subs.append({
        "index": idx,
        "start": format_timestamp(start),
        "end": format_timestamp(end),
        "text": formatted,
        "edited": False,
        "font": "Arial",
        "size": 48,
        "color": "#FFFFFF",
        "position": "bottom"
    })

# === Save .srt ===
with open(OUTPUT_SRT, "w", encoding="utf-8") as f:
    for block in formatted_blocks:
        f.write(block + "\n")

# === Save editable JSON ===
with open(OUTPUT_EDITABLE_JSON, "w", encoding="utf-8") as f:
    json.dump(editable_subs, f, indent=2)

print("✅ Formatação concluída!")
print(f"💬 SRT salvo em: {OUTPUT_SRT}")
print(f"🧩 JSON editável salvo em: {OUTPUT_EDITABLE_JSON}")
