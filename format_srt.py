import os
import re
from datetime import timedelta

# === Parameters ===
MAX_LINE_LENGTH = 42
MAX_LINES = 2
MAX_CPS = 17  # Typical max for adult content
MEDIA_FOLDER = "Media"
INPUT_FILE = os.path.join(MEDIA_FOLDER, "output.srt")
OUTPUT_SRT = os.path.join(MEDIA_FOLDER, "output-formatted.srt")
OUTPUT_ASS = os.path.join(MEDIA_FOLDER, "output-formatted.ass")

# === Helpers ===
def format_timestamp(seconds):
    td = timedelta(seconds=seconds)
    hours, remainder = divmod(td.seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    millis = int(td.microseconds / 1000)
    return f"{hours:02}:{minutes:02}:{seconds:02},{millis:03}"

def parse_timestamp(ts):
    h, m, rest = ts.split(":")
    s, ms = rest.split(",")
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000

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

# === Process SRT ===
with open(INPUT_FILE, "r", encoding="utf-8") as f:
    lines = f.readlines()

formatted_srt_blocks = []
ass_events = []
buffer = []
idx = 1
start_time = None
end_time = None
start_str = ""
end_str = ""

for line in lines:
    line = line.strip()
    if line.isdigit():
        continue  # skip original index
    elif "-->" in line:
        start_str, end_str = line.split(" --> ")
        start_time = parse_timestamp(start_str)
        end_time = parse_timestamp(end_str)
    elif line == "":
        if buffer:
            original = " ".join(buffer).strip()
            formatted = smart_line_break(original)
            cps = calculate_cps(formatted, start_time, end_time)

            # === Add to .srt
            block = f"{idx}\n{start_str} --> {end_str}\n{formatted}\n"
            formatted_srt_blocks.append(block)

            # === Add to .ass
            start_ass = start_str.replace(',', '.')
            end_ass = end_str.replace(',', '.')
            text_ass = formatted.replace("\n", r"\N")
            ass_events.append(f"Dialogue: 0,{start_ass},{end_ass},Default,,0,0,0,,{text_ass}")

            idx += 1
            buffer = []
    else:
        buffer.append(line)

# If last block wasn't closed by empty line
if buffer:
    original = " ".join(buffer).strip()
    formatted = smart_line_break(original)
    cps = calculate_cps(formatted, start_time, end_time)
    block = f"{idx}\n{start_str} --> {end_str}\n{formatted}\n"
    formatted_srt_blocks.append(block)

    start_ass = start_str.replace(',', '.')
    end_ass = end_str.replace(',', '.')
    text_ass = formatted.replace("\n", r"\N")
    ass_events.append(f"Dialogue: 0,{start_ass},{end_ass},Default,,0,0,0,,{text_ass}")

# === Save .srt ===
with open(OUTPUT_SRT, "w", encoding="utf-8") as f:
    for block in formatted_srt_blocks:
        f.write(block + "\n")

# === Save .ass ===
ass_header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, Bold, Italic, Alignment, MarginL, MarginR, MarginV, BorderStyle, Outline, Shadow, Encoding
Style: Default,Arial,48,&H00FFFFFF,-1,0,2,60,60,30,1,1,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

with open(OUTPUT_ASS, "w", encoding="utf-8") as f:
    f.write(ass_header + "\n".join(ass_events))

# === Summary ===
print("✅ Formatting complete!")
print(f"💬 SRT saved to: {OUTPUT_SRT}")
print(f"💬 ASS saved to: {OUTPUT_ASS}")
