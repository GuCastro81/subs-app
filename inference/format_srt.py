import os
import json
from datetime import timedelta
import re

# Parameters
MAX_LINE_LENGTH = 42
MAX_LINES = 2
MAX_CPS = 17
MEDIA_FOLDER = "Media"
EDITABLE_FOLDER = "editable_subs"
INPUT_JSON = os.path.join(MEDIA_FOLDER, "IACP website.json")  # nome real do infer
OUTPUT_SRT = os.path.join(MEDIA_FOLDER, "output-formatted.srt")
OUTPUT_EDITABLE_JSON = os.path.join(EDITABLE_FOLDER, "output.json")
ESTIMATED_TOTAL_DURATION = 60  # segundos (pode vir de Whisper no futuro)

os.makedirs(EDITABLE_FOLDER, exist_ok=True)

def format_timestamp(seconds):
    td = timedelta(seconds=seconds)
    return f"{td.seconds//3600:02}:{(td.seconds%3600)//60:02}:{td.seconds%60:02},{td.microseconds//1000:03}"

def find_best_split(text):
    if len(text) <= MAX_LINE_LENGTH:
        return text
    split_zone = min(len(text), MAX_LINE_LENGTH + 20)
    for p in ['.', '?', '!']:
        punct_pos = text.rfind(p, 0, split_zone)
        if punct_pos != -1:
            return text[:punct_pos+1].strip() + r'\N' + text[punct_pos+1:].strip()
    comma_pos = text.rfind(',', 0, split_zone)
    if comma_pos != -1:
        return text[:comma_pos+1].strip() + r'\N' + text[comma_pos+1:].strip()
    conj_pattern = r'\b(and|but|or|so|porque|mais|mas)\b'
    conj_matches = list(re.finditer(conj_pattern, text, re.IGNORECASE))
    for match in conj_matches:
        if match.start() > MAX_LINE_LENGTH:
            return text[:match.start()].strip() + r'\N' + text[match.start():].strip()
    space_pos = text.rfind(' ', 0, split_zone)
    if space_pos != -1:
        return text[:space_pos].strip() + r'\N' + text[space_pos:].strip()
    return text

def smart_split_segment(segment):
    text = segment['text'].strip()
    start = segment['start']
    end = segment['end']
    duration = end - start
    total_chars = len(text)
    if total_chars == 0 or duration <= 0:
        return []
    cps = total_chars / duration
    if cps <= MAX_CPS and len(text) <= MAX_LINE_LENGTH * MAX_LINES:
        return [{'start': start, 'end': end, 'text': text}]
    char_time = duration / total_chars
    splits = []
    current_text = text
    current_start = start
    while current_text:
        best_text = find_best_split(current_text)
        raw_text = best_text.replace(r'\N', '')
        segment_chars = len(raw_text)
        current_end = current_start + segment_chars * char_time
        splits.append({
            'start': current_start,
            'end': current_end,
            'text': best_text
        })
        current_text = current_text[len(raw_text):].strip()
        current_start = current_end
    return splits

# === Load input
with open(INPUT_JSON, 'r', encoding='utf-8') as f:
    data = json.load(f)

# === Check format and build segments with timestamps if missing
if isinstance(data, dict) and "segments" in data and isinstance(data["segments"][0], str):
    raw_segments = data["segments"]
    total_chars = sum(len(s) for s in raw_segments)
    current_time = 0
    segments = []
    for s in raw_segments:
        duration = (len(s) / total_chars) * ESTIMATED_TOTAL_DURATION
        segments.append({
            "start": current_time,
            "end": current_time + duration,
            "text": s
        })
        current_time += duration
else:
    segments = data  # assume already has start/end

# === Format output
formatted_blocks = []
editable_subs = []
idx = 1

for seg in segments:
    split_segments = smart_split_segment(seg)
    for split in split_segments:
        start_ts = format_timestamp(split['start'])
        end_ts = format_timestamp(split['end'])
        srt_text = split['text'].replace(r'\N', '\n')
        json_text = split['text']
        position = 'bottom'
        block = f"{idx}\n{start_ts} --> {end_ts}\n{srt_text}\n"
        formatted_blocks.append(block)
        editable_subs.append({
            'index': idx,
            'start': start_ts,
            'end': end_ts,
            'text': json_text,
            'edited': False,
            'font': 'Arial',
            'size': 48,
            'color': '#FFFFFF',
            'position': position
        })
        idx += 1

with open(OUTPUT_SRT, 'w', encoding='utf-8') as f:
    for block in formatted_blocks:
        f.write(block + '\n')

with open(OUTPUT_EDITABLE_JSON, 'w', encoding='utf-8') as f:
    json.dump(editable_subs, f, indent=2)

print("✅ Final splitting + timing complete!")
print(f"💬 SRT saved at: {OUTPUT_SRT}")
print(f"🧩 Editable JSON saved at: {OUTPUT_EDITABLE_JSON}")
