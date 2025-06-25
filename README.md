# 🧠 Subs App – AI-Powered Subtitle Platform

A professional, modular subtitle platform built in Python using AI.  
Inspired by tools like Maestra and Rev, it supports the entire subtitle pipeline: from transcription and segmentation to formatting, translation, and export — with compliance to Netflix and BBC style guides.

---

## 🚀 Features

- 🎙 **Transcription** with Whisper  
- 🧠 **Subtitle segmentation** using fine-tuned T5 model  
- ✂️ **Heuristic formatting** (line breaking, punctuation, CPS control)  
- 🌍 **Translation** into Portuguese, French, and Spanish using GPT API  
- 📐 **Netflix-style export**: `.srt` and `.ass`  
- 🖋 **Subtitle styling**: font, size, color, alignment (`.ass`)  
- 🧩 **Editable JSON** format for future web UI  
- 🔬 **Modular architecture**: `transcribe → segment → format → translate → export`

---

## 📁 Folder Structure

```
subs-app/
├── data/
│   └── dataset/
│       ├── OPUS/                # Raw OpenSubtitles .txt files
│       │   ├── train/
│       │   ├── val/
│       │   └── test/
│       └── Formatted/           # Preprocessed samples ready for training
│           ├── train/
│           │   ├── sample_0000/
│           │   │   ├── transcript.txt
│           │   │   ├── target.txt
│           │   │   └── reference.srt
├── editable_subs/               # Human-editable subtitles (.json)
├── evaluation/                  # Evaluation and metrics
├── export/                      # SRT and ASS export scripts
├── inference/                   # Inference + formatting + translation
├── Training/                    # T5 training + model checkpoints
├── Media/                       # Raw media files (audio/video)
├── logs/                        # Training logs (TensorBoard)
├── requirements.txt
└── README.md
```

---

## 📦 Dataset Preprocessing

We now use **OpenSubtitles v2024 (OPUS)** instead of VT-SSum.

### Step 1: Prepare `transcript.txt`, `target.txt`, and `reference.srt`
```bash
python data/prepare_dataset.py
```

This script:
- Reads `.txt` files from `data/dataset/OPUS/train|val|test/`
- Groups 1–3 sentences per sample
- Outputs samples to `data/dataset/Formatted/`

### Step 2: Format `reference.srt` with heuristic line-breaking
```bash
python data/format_reference_srt.py
```

This improves `reference.srt` formatting with:
- Smart punctuation-based line breaks
- 2-line max per subtitle
- CPS limit (`MAX_CPS = 17`)

---

## 🧠 Model Training (T5 Segmenter)

To train the segmentation model:
```bash
python Training/train_segmenter.py
```

This fine-tunes a `t5-small` or `t5-large` model to learn subtitle splitting from `transcript.txt` → `target.txt`.

---

## 🧪 Evaluation

```bash
python evaluation/log_metrics.py
tensorboard --logdir logs
```

Track metrics like ROUGE-1, ROUGE-L, and training loss via TensorBoard.

---

## ✨ Inference Pipeline

To run a full pipeline on a new media file:
```bash
python inference/transcribe.py        # Audio → transcript
python inference/infer_segmenter.py   # Transcript → segments
python inference/format_srt.py        # Format to .srt-style
python export/export_srt.py           # Export .srt
python export/export_ass.py           # Export styled .ass
```

---

## 🔧 Editable JSON Format

To generate a human-editable JSON subtitle file for web UI:
```bash
python generate_metadata.py
```

---

## ✅ requirements.txt

```
openai
moviepy
python-dotenv
whisper
torch
transformers==4.38.2
tokenizers==0.15.2
datasets
evaluate
srt
nltk
rouge_score
```

---

## 🧪 Coming Soon

- ✅ Web editor for collaborative subtitling  
- ✅ Auto style tuning based on speaker emotion  
- ✅ Voice separation and speaker labeling  
- ✅ Visual UI for positioning subtitles

---

## 📄 License

MIT License.
