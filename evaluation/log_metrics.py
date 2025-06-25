# export_predictions.py

import pandas as pd
import numpy as np
from pathlib import Path
from datasets import Dataset
from transformers import (
    T5Tokenizer,
    T5ForConditionalGeneration
)
from evaluate import load as load_metric

# === Caminho corrigido ===
DEV_PATH = Path("data/dataset/Formatted/dev")

# === Função para carregar os exemplos ===
def load_samples(base_path):
    samples = []
    for sample_dir in sorted(base_path.iterdir()):
        transcript_file = sample_dir / "transcript.txt"
        reference_file = sample_dir / "reference.srt"
        if transcript_file.exists() and reference_file.exists():
            transcript = transcript_file.read_text(encoding="utf-8").strip()
            reference = reference_file.read_text(encoding="utf-8").strip().replace('\n', r" \\N ")
            samples.append({"transcript": transcript, "reference": reference})
    return samples

# === Carregamento ===
samples = load_samples(DEV_PATH)
dataset = Dataset.from_list(samples)

# === Tokenizer e modelo ===
tokenizer = T5Tokenizer.from_pretrained("segmenter_model_local")
model = T5ForConditionalGeneration.from_pretrained("segmenter_model_local")

# === ROUGE ===
rouge = load_metric("rouge")

# === Geração de legendas e cálculo do ROUGE-L ===
results = []
for example in samples:
    input_ids = tokenizer(example["transcript"], return_tensors="pt", truncation=True, max_length=512).input_ids
    output_ids = model.generate(input_ids, max_length=256, num_beams=4, early_stopping=True)
    prediction = tokenizer.decode(output_ids[0], skip_special_tokens=True)

    # Calcular ROUGE-L
    rouge_result = rouge.compute(
        predictions=[prediction],
        references=[example["reference"]],
        use_stemmer=True
    )
    rouge_l = float(rouge_result["rougeL"])

    results.append({
        "transcript": example["transcript"],
        "prediction": prediction,
        "reference": example["reference"],
        "rougeL": rouge_l
    })

# === Exportar para CSV ===
df = pd.DataFrame(results)
df.to_csv("predictions_dev.csv", index=False)
print("✅ Resultados salvos em predictions_dev.csv")
