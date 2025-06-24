import os
import json

# === Paths ===
MEDIA_FOLDER = "Media"
EDITABLE_FOLDER = "editable_subs"
INPUT_JSON = os.path.join(EDITABLE_FOLDER, "output.json")
OUTPUT_ASS = os.path.join(MEDIA_FOLDER, "output-final.ass")

# === Helpers ===
def ass_timestamp(srt_time):
    return srt_time.replace(",", ".")

def get_alignment_code(position):
    return {
        "bottom": 2,  # Bottom center
        "top": 8      # Top center
    }.get(position.lower(), 2)

# === Load editable subs ===
with open(INPUT_JSON, "r", encoding="utf-8") as f:
    subs = json.load(f)

# === ASS Header (fixed) ===
ass_header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
Collisions: Normal
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
"""

# === Collect unique styles (with full fields) ===
style_map = {}
style_blocks = []
for sub in subs:
    key = (sub["font"], sub["size"], sub["color"], sub["position"])
    if key not in style_map:
        style_name = f"Style_{len(style_map)}"
        style_map[key] = style_name
        font, size, color, pos = key
        alignment = get_alignment_code(pos)
        style_line = (
            f"Style: {style_name},{font},{size},"
            f"&H00{color[5:7]}{color[3:5]}{color[1:3]},"
            f"&H000000FF,&H00000000,&H00000000,"  # SecondaryColour, OutlineColour, BackColour
            f"-1,0,0,0,100,100,0,0,"               # Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle
            f"1,1,0,"                               # BorderStyle, Outline, Shadow
            f"{alignment},10,10,10,1"              # Alignment, Margins, Encoding
        )
        style_blocks.append(style_line)

# === Build Events ===
ass_events = ["[Events]",
"Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]

for sub in subs:
    start = ass_timestamp(sub["start"])
    end = ass_timestamp(sub["end"])
    text = sub["text"].replace("\n", r"\N")
    style_name = style_map[(sub["font"], sub["size"], sub["color"], sub["position"])]
    ass_line = f"Dialogue: 0,{start},{end},{style_name},,0,0,0,,{text}"
    ass_events.append(ass_line)

# === Write .ass file ===
with open(OUTPUT_ASS, "w", encoding="utf-8") as f:
    f.write(ass_header + "\n")
    f.write("\n".join(style_blocks) + "\n\n")
    f.write("\n".join(ass_events))

print("✅ .ASS export complete and compatible with Aegisub!")
print(f"💬 File saved at: {OUTPUT_ASS}")
