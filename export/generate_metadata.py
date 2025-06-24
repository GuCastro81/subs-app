import os
import json

# Caminho da pasta onde os arquivos já estão
TARGET_FOLDER = "/Users/gustavocastro/subs-app/Dataset/dataset_small/iacp_001"

# Procura traduções presentes na pasta
languages = []
for fname in os.listdir(TARGET_FOLDER):
    if fname.startswith("translation_") and fname.endswith(".srt"):
        lang = fname.split("_")[1].split(".")[0]
        languages.append(lang)

# Monta o dicionário de metadata
metadata = {
    "source": "IACP website",
    "language": "en",
    "has_translations": sorted(list(set(languages)))
}

# Salva o arquivo JSON
metadata_path = os.path.join(TARGET_FOLDER, "metadata.json")
with open(metadata_path, "w", encoding="utf-8") as f:
    json.dump(metadata, f, indent=2, ensure_ascii=False)

print(f"✅ metadata.json criado em: {metadata_path}")
