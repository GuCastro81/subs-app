import os
import json

# === Paths ===
EDITABLE_FOLDER = "editable_subs"
MEDIA_FOLDER = "Media"
INPUT_JSON = os.path.join(EDITABLE_FOLDER, "output.json")
OUTPUT_SRT = os.path.join(MEDIA_FOLDER, "output-final.srt")

# === Helpers ===
def format_timestamp(srt_time):
    # Convert "00:00:12,000" to "00:00:12,000"
    return srt_time  # already in correct format

# === Load editable subs ===
with open(INPUT_JSON, "r", encoding="utf-8") as f:
    subs = json.load(f)

# ✅ Ordena os blocos por tempo de início
subs = sorted(subs, key=lambda x: x["start"])

# === Write SRT ===
with open(OUTPUT_SRT, "w", encoding="utf-8") as f:
    for sub in subs:
        f.write(f"{sub['index']}\n")
        f.write(f"{format_timestamp(sub['start'])} --> {format_timestamp(sub['end'])}\n")
        f.write(f"{sub['text']}\n\n")

print("✅ Clean .SRT export complete!")
print(f"💬 File saved at: {OUTPUT_SRT}")
