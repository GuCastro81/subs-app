from pathlib import Path
from datasets import Dataset
from transformers import (
    T5Tokenizer,
    T5ForConditionalGeneration,
    Trainer,
    TrainingArguments
)

# === Caminho base dos dados ===
BASE_PATH = Path("data/dataset/Formatted/train")

# === Carregamento dos dados ===
samples = []
for sample_dir in sorted(BASE_PATH.iterdir())[:20]:  # limite temporário
    transcript_file = sample_dir / "transcript.txt"
    target_file = sample_dir / "target.txt"  # NOVO
    if transcript_file.exists() and target_file.exists():
        transcript = transcript_file.read_text(encoding="utf-8").strip()
        target = target_file.read_text(encoding="utf-8").strip()
        samples.append({"input_text": transcript, "target_text": target})

print(f"🔢 Total de amostras carregadas: {len(samples)}")

# 🔍 Remover exemplos inválidos
clean_samples = [
    s for s in samples
    if isinstance(s["input_text"], str) and s["input_text"].strip()
    and isinstance(s["target_text"], str) and s["target_text"].strip()
]

print(f"🧼 Amostras válidas após limpeza: {len(clean_samples)}")

dataset = Dataset.from_list(clean_samples)

# === Tokenizador e modelo ===
tokenizer = T5Tokenizer.from_pretrained("t5-small")
model = T5ForConditionalGeneration.from_pretrained("t5-small")

# === Preprocessamento ===
def preprocess(example):
    inputs = tokenizer(
        example["input_text"],
        padding="max_length",
        truncation=True,
        max_length=512
    )
    targets = tokenizer(
        example["target_text"],
        padding="max_length",
        truncation=True,
        max_length=512
    )
    return {
        "input_ids": inputs["input_ids"],
        "attention_mask": inputs["attention_mask"],
        "labels": targets["input_ids"]
    }

# === Tokenização dos dados ===
dataset_tokenized = dataset.map(preprocess, batched=False)

# 🔍 Confirmar colunas
print("\n🧪 Campos antes da limpeza:", dataset_tokenized.column_names)

# 🔧 Remover colunas extras
dataset_tokenized = dataset_tokenized.remove_columns(
    [col for col in dataset_tokenized.column_names if col not in ["input_ids", "attention_mask", "labels"]]
)

print("✅ Campos após limpeza:", dataset_tokenized.column_names)

# === Configuração do treinamento ===
training_args = TrainingArguments(
    output_dir="segmenter_model_local",
    num_train_epochs=5,
    per_device_train_batch_size=1,
    logging_steps=1,
    save_strategy="epoch",
    evaluation_strategy="no",
    report_to="tensorboard",
    logging_dir="logs",
    remove_unused_columns=False
)

# === Treinador ===
trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=dataset_tokenized,
    tokenizer=tokenizer
)

# === Treinar ===
trainer.train()

# === Salvar modelo ===
trainer.save_model("segmenter_model_local")
tokenizer.save_pretrained("segmenter_model_local")
print("✅ Modelo salvo em segmenter_model_local")
