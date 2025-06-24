import re
from pathlib import Path
from datetime import timedelta

# === CONFIGURAÇÃO ===
BASE_DIR = Path("data/dataset/Formatted")
ESTIMATED_TOTAL_DURATION = 60  # duração estimada por sample (s)

MAX_LINE_LENGTH = 42
MAX_LINES = 2
MAX_CPS = 17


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
            return text[:punct_pos + 1].strip() + '\n' + text[punct_pos + 1:].strip()

    comma_pos = text.rfind(',', 0, split_zone)
    if comma_pos != -1:
        return text[:comma_pos + 1].strip() + '\n' + text[comma_pos + 1:].strip()

    conj_pattern = r'\b(and|but|or|so|porque|mais|mas)\b'
    for match in re.finditer(conj_pattern, text, re.IGNORECASE):
        if match.start() > MAX_LINE_LENGTH:
            return text[:match.start()].strip() + '\n' + text[match.start():].strip()

    space_pos = text.rfind(' ', 0, split_zone)
    if space_pos != -1:
        return text[:space_pos].strip() + '\n' + text[space_pos:].strip()

    return text


def smart_split(text, start, end):
    text = text.strip()
    duration = end - start
    total_chars = len(text)
    if total_chars == 0 or duration <= 0:
        return []

    cps = total_chars / duration
    if cps <= MAX_CPS and len(text) <= MAX_LINE_LENGTH * MAX_LINES:
        return [{'start': start, 'end': end, 'text': text}]

    char_time = duration / total_chars
    segments = []
    current_text = text
    current_start = start

    while current_text:
        best_text = find_best_split(current_text)
        raw_text = best_text.replace('\n', '')
        seg_chars = len(raw_text)
        current_end = current_start + seg_chars * char_time
        segments.append({
            'start': current_start,
            'end': current_end,
            'text': best_text
        })
        current_text = current_text[len(raw_text):].strip()
        current_start = current_end

    return segments


def reformat_srt(srt_path):
    lines = srt_path.read_text(encoding="utf-8").splitlines()
    blocks = []
    i = 0
    while i < len(lines):
        if lines[i].isdigit():
            i += 1  # skip index
            i += 1  # skip timestamp
            text = []
            while i < len(lines) and lines[i].strip():
                text.append(lines[i])
                i += 1
            blocks.append(" ".join(text).strip())
        else:
            i += 1

    total_chars = sum(len(b) for b in blocks)
    current_time = 0.0
    refined = []

    for block in blocks:
        duration = (len(block) / total_chars) * ESTIMATED_TOTAL_DURATION if total_chars > 0 else 2.0
        segments = smart_split(block, current_time, current_time + duration)
        for seg in segments:
            start_ts = format_timestamp(seg['start'])
            end_ts = format_timestamp(seg['end'])
            refined.append(f"{len(refined)+1}\n{start_ts} --> {end_ts}\n{seg['text']}\n")
        current_time += duration + 0.2

    return "".join(refined)


def apply_to_all():
    for split in ["train", "val", "test"]:
        print(f"\n🔍 Formatando legendas em: {split}/")
        split_dir = BASE_DIR / split
        for sample_dir in sorted(split_dir.glob("sample_*")):
            srt_file = sample_dir / "reference.srt"
            if srt_file.exists():
                refined = reformat_srt(srt_file)
                srt_file.write_text(refined, encoding="utf-8")
        print(f"✅ Concluído: {split}/")


if __name__ == "__main__":
    apply_to_all()
