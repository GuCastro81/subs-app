# inference/infer_segmenter.py

from transformers import T5Tokenizer, T5ForConditionalGeneration
from pathlib import Path
import torch
import json

# === File paths ===
input_path = Path("Media/IACP website.txt")
output_path = Path("Media/IACP website.json")
model_path = Path("segmenter_model_local")

# === Load model and tokenizer locally ===
model = T5ForConditionalGeneration.from_pretrained(model_path, local_files_only=True)
tokenizer = T5Tokenizer.from_pretrained(model_path, local_files_only=True)

# === Read transcript ===
text = input_path.read_text(encoding="utf-8").strip()
input_ids = tokenizer.encode(text, return_tensors="pt", truncation=True, max_length=1024)

# === Generate segmented output ===
with torch.no_grad():
    outputs = model.generate(
        input_ids,
        max_length=512,
        num_beams=4,
        early_stopping=True
    )

prediction = tokenizer.decode(outputs[0], skip_special_tokens=True)

# === Split into segments (model uses \\N as marker)
if "\\N" in prediction or "\\n" in prediction:
    segments = prediction.replace("\\n", "\\N").replace("\n", "\\N").split("\\N")
else:
    import re
    segments = re.split(r"(?<=[.!?])\s+", prediction)

segments = [s.strip() for s in segments if s.strip()]

# === Save as segments.json for use with format_srt.py ===
output_data = { "segments": segments }
with output_path.open("w", encoding="utf-8") as f:
    json.dump(output_data, f, ensure_ascii=False, indent=2)

print(f"✅ Segmented JSON saved to {output_path}")
