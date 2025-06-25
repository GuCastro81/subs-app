import os
import re
from openai import OpenAI

# === Setup OpenAI client ===
client = OpenAI(api_key="your-api-key-here")  # Replace with your actual key

# === Prompt for target language ===
target_language = input("🌍 Translate subtitles to (e.g., pt, fr, es): ").strip().lower()

# === Parameters ===
MAX_LINE_LENGTH = 42
MAX_LINES = 2
MAX_CPS = 17  # Netflix adult max

# === Helpers ===

def format_text(text):
    text = re.sub(r"\.\.\.", "…", text)               # Smart ellipsis
    text = re.sub(r"\s+", " ", text).strip()          # Cleanup spaces
    return smart_line_break(text)

def smart_line_break(text):
    # Try to break on punctuation or conjunctions
    tokens = re.split(r'(?<=[.,;!?])\s+|(?=\b(?:and|or|but|e|ou|mas|ou seja|então|porque)\b)', text)
    lines, current = [], ""
    
    for token in tokens:
        token = token.strip()
        if not token:
            continue
        if len(current + " " + token) <= MAX_LINE_LENGTH:
            current += (" " if current else "") + token
        else:
            lines.append(current.strip())
            current = token
    if current:
        lines.append(current.strip())

    return "\n".join(lines[:MAX_LINES])

def calculate_cps(text, start, end):
    duration = float(end) - float(start)
    if duration == 0:
        return 999  # Avoid division by zero
    return len(text.replace("\n", " ")) / duration

# === Load original subtitles ===
with open("Media/output.srt", "r", encoding="utf-8") as file:
    lines = file.readlines()

translated_lines = []
text_buffer = []
timecode = ""
subtitle_number = ""
start_time = 0
end_time = 0

for line in lines:
    stripped = line.strip()

    if stripped.isdigit():
        subtitle_number = stripped
        translated_lines.append(f"{subtitle_number}\n")

    elif "-->" in stripped:
        timecode = stripped
        translated_lines.append(f"{timecode}\n")
        start_time = float(re.search(r"(\d+):(\d+):(\d+),(\d+)", stripped).group(1)) * 3600 + \
                     float(re.search(r"(\d+):(\d+):(\d+),(\d+)", stripped).group(2)) * 60 + \
                     float(re.search(r"(\d+):(\d+):(\d+),(\d+)", stripped).group(3)) + \
                     float(re.search(r"(\d+):(\d+):(\d+),(\d+)", stripped).group(4)) / 1000
        end_match = re.findall(r"-->\s*(\d+):(\d+):(\d+),(\d+)", stripped)
        end_time = int(end_match[0][0]) * 3600 + int(end_match[0][1]) * 60 + int(end_match[0][2]) + int(end_match[0][3]) / 1000

    elif stripped == "":
        if text_buffer:
            original_text = " ".join(text_buffer)
            response = client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": f"You are a professional subtitle translator. Translate the following into {target_language}, following Netflix subtitle guidelines."},
                    {"role": "user", "content": original_text},
                ],
                temperature=0.3,
            )
            translated = response.choices[0].message.content.strip()
            formatted = format_text(translated)

            # CPS calculation
            cps = calculate_cps(formatted, start_time, end_time)
            if cps > MAX_CPS:
                print(f"⚠️ High CPS ({cps:.1f}) in subtitle {subtitle_number}:")
                print(f"   {formatted.replace(chr(10), ' | ')}")

            translated_lines.append(formatted + "\n\n")
            text_buffer = []

    else:
        text_buffer.append(stripped)

# === Save translated file ===
output_file = f"Media/output-translated-{target_language}.srt"
with open(output_file, "w", encoding="utf-8") as f:
    f.writelines(translated_lines)

print(f"\n✅ Translation + formatting complete! File saved to:\n📁 {output_file}")
