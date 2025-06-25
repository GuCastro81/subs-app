import os
import random
from pathlib import Path
from datetime import timedelta
import srt

# === CONFIGURAÇÃO ===
RAW_DIR = Path("data/dataset/OPUS")  # Contém subpastas train/val/test com .txt
OUT_DIR = Path("data/dataset/Formatted")
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Parâmetros do dataset
MIN_GROUP = 1
MAX_GROUP = 3
MAX_SAMPLES_PER_SPLIT = {
    "train": 1000,
    "val": 200,
    "test": 200
}

# Função de limpeza
def clean(text):
    return " ".join(text.strip().split())

# Geração de .srt fictício com timestamps proporcionais
def generate_srt_blocks(blocks):
    subs = []
    current_time = 0.0
    for idx, lines in enumerate(blocks):
        content = "\n".join(lines)
        duration = max(1.5, len(content) / 14.0)
        subs.append(srt.Subtitle(
            index=
