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
INPUT_JSON = os.path.join(MEDIA_FOLDER, "segments.json")
OUTPUT_SRT = os.path.join(MEDIA_FOLDER, "output-formatted.srt")
OUTPUT_EDITABLE_JSON = os.path.join(EDITABLE_FOLDER, "output.json")

os.makedirs(EDITABLE_FOLDER, exist_ok=True)

def format_timestamp(seconds):
    td = timedelta(seconds=seconds)
    return f"{td.seconds//3600:02}:{(td.seconds%3600)//60:02}:{td.seconds%60:02},{td.microseconds//1000:03}"

def find_best_split(text):
    if len(text) <= MAX_LINE_LENGTH:
        return text  # No split needed

    # Allow a little buffer to catch nearby splits
    split_zone = min(len(text), MAX_LINE_LENGTH + 20)

    # Prioritize last comma within split zone
    comma_pos = text.rfind(',', 0, split_zone)
    if comma_pos != -1:
        return text[:comma_pos+1].strip() + r'\N' + text[comma_pos+1:].strip()

    # Then prioritize first conjunction AFTER split zone
    conj_pattern = r'\b(and|but|or|so|porque|mais|mas)\b'
    conj_matches = list(re.finditer(conj_pattern, text, re.IGNORECASE))
    for match in conj_matches:
        if match.start() > MAX_LINE_LENGTH:
            return text[:match.start()].strip() + r'\N' + text[match.start():].strip()

    # Fallback: last space before split zone
    space_pos = text.rfind(' ', 0, split_zone)
    if space_pos != -1:
        return text[:space_pos].strip() + r'\N' + text[space_pos:].strip()

    return text  # No good split found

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
        segment_chars = len(best_text.replace(r'\N', ''))
        current_end = current_start + segment_chars * char_time
        splits.append({
            'start': current_start,
            'end': current_end,
            'text': best_text
        })
        current_start = current_end
        current_text = current_text.replace(best_text.replace(r'\N', ' '), '', 1).strip()

    return splits

with open(INPUT_JSON, 'r', encoding='utf-8') as f:
    segments = json.load(f)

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
            'position': 'bottom'
        })
        idx += 1

with open(OUTPUT_SRT, 'w', encoding='utf-8') as f:
    for block in formatted_blocks:
        f.write(block + '\n')

with open(OUTPUT_EDITABLE_JSON, 'w', encoding='utf-8') as f:
    json.dump(editable_subs, f, indent=2)

print("✅ Final natural splitting (manual-style) complete!")
print(f"💬 SRT saved at: {OUTPUT_SRT}")
print(f"🧩 Editable JSON saved at: {OUTPUT_EDITABLE_JSON}")
