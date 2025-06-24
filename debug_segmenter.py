import os
import re
import torch
from transformers import T5Tokenizer, T5ForConditionalGeneration

# === Paths ===
BASE_DIR = "Dataset/dataset_small/iacp_001"
TRANSCRIPT_PATH = os.path.join(BASE_DIR, "transcript.txt")
REFERENCE_ASS_PATH = os.path.join(BASE_DIR, "reference.ass")
MODEL_DIR = "segmenter_model"

# === Load transcript input ===
with open(TRANSCRIPT_PATH, "r", encoding="utf-8") as f:
    raw_input = f.read().strip()

# === Extract clean target text from .ass ===
def extract_clean_text_from_ass(ass_lines):
    dialogue_lines = [line for line in ass_lines if line.startswith("Dialogue:")]
    full_text = []
    for line in dialogue_lines:
        parts = line.strip().split(",", 9)
        if len(parts) == 10:
            text = parts[9]
            text = re.sub(r"{.*?}", "", text)  # remove tags like {\an8}
            full_text.append(text.strip())
    return r" \N ".join(full_text)

with open(REFERENCE_ASS_PATH, "r", encoding="utf-8") as f:
    ass_lines = f.readlines()

raw_target = extract_clean_text_from_ass(ass_lines)

# === Load trained model ===
tokenizer = T5Tokenizer.from_pretrained(MODEL_DIR)
model = T5ForConditionalGeneration.from_pretrained(MODEL_DIR)

# === Tokenize input and generate prediction ===
input_ids = tokenizer(raw_input, return_tensors="pt").input_ids
with torch.no_grad():
    output_ids = model.generate(input_ids, max_length=512)
    predicted = tokenizer.decode(output_ids[0], skip_special_tokens=True)

# === Display comparison ===
print("\n🔹 INPUT (transcript.txt):\n")
print(raw_input[:500] + "...\n" if len(raw_input) > 500 else raw_input)

print("\n✅ TARGET (reference.ass → cleaned):\n")
print(raw_target.replace(r'\N', '\n')[:500] + "...\n" if len(raw_target) > 500 else raw_target.replace(r'\N', '\n'))

print("\n🔮 PREDICTION (model output):\n")
print(predicted.replace(r'\N', '\n')[:500] + "...\n" if len(predicted) > 500 else predicted.replace(r'\N', '\n'))
