import os
import json
import re
from datetime import timedelta

# === Parameters ===
MAX_LINE_LENGTH = 42
MAX_LINES = 2
MAX_CPS = 17
MEDIA_FOLDER = "Media"
EDITABLE_FOLDER = "editable_subs"
INPUT_JSON = os.path.join(MEDIA_FOLDER, "segments.json")
OUTPUT_SRT = os.path.join(MEDIA_FOLDER, "output-formatted.srt")
OUTPUT_EDITABLE_JSON = os.path.join(EDITABLE_FOLDER, "output.json")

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
    # If the text is already short enough, no split needed
    if len(text) <= MAX_LINE_LENGTH:
        return text

    # Try to split at the last punctuation within the limit
    break_point = -1
    for p in ".!?,;:":
        pos = text.rfind(p, 0, MAX_LINE_LENGTH)
        if pos > break_point:
            break_point = pos + 1  # After punctuation

    # If no punctuation found, split at last space
    if break_point <= 0:
        break_point = text.rfind(" ", 0, MAX_LINE_LENGTH)
    if break_point <= 0:
        break_point = MAX_LINE_LENGTH  # Fallback to hard split

    # Insert \N at break point, ensuring no space issues
    return text[:break_point].rstrip() + r"\N" + text[break_point:].lstrip()

# === Load raw segments ===
with open(INPUT_JSON, "r", encoding="utf-8") as f:
    segments = json.load(f)

formatted_blocks = []
editable_subs = []

for idx, seg in enumerate(segments, 1):
    text = seg["text"].strip()
    start = seg["start"]
    end = seg["end"]

    if text == "" or (end - start) < 0.5:
        continue

    formatted_text = smart_line_break(text)
    cps = calculate_cps(formatted_text.replace(r"\N", ""), start, end)

    # === For .srt, use \n instead of \N
    srt_text = formatted_text.replace(r"\N", "\n")
    
    # === For editable JSON, keep \N
    json_text = formatted_text

    block = f"{idx}\n{format_timestamp(start)} --> {format_timestamp(end)}\n{srt_text}\n"
    formatted_blocks.append(block)

    editable_subs.append({
        "index": idx,
        "start": format_timestamp(start),
        "end": format_timestamp(end),
        "text": json_text,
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

print("✅ SRT formatting clean and correct!")
print(f"💬 SRT saved at: {OUTPUT_SRT}")
print(f"🧩 Editable JSON saved at: {OUTPUT_EDITABLE_JSON}")
