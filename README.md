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

subs-app/
├── config/ # Style config (font, size, color)
├── data/
│ └── dataset/
│ ├── VT-SSum-main/ # Raw JSON data with segmented sentences
│ └── Formatted/ # Preprocessed train/dev/test samples
├── editable_subs/ # Human-editable JSON subtitles
├── evaluation/ # Model evaluation scripts
├── export/
│ ├── export_srt.py
│ └── export_ass.py
├── inference/
│ ├── infer_segmenter.py # Use trained T5 model to segment new transcript
│ ├── transcribe.py # Audio → transcript
│ └── translate.py # Subtitle → translated subtitle
├── logs/ # TensorBoard logs
├── Media/ # Input media and working files
├── Training/
│ ├── segmenter_model/ # Fine-tuned T5 model
│ ├── segmenter_model_local/ # Locally saved model
│ └── train_segmenter.py # Script to train segmenter on SRT targets
├── format_srt.py # Heuristic formatter (line breaks, CPS, etc.)
├── generate_metadata.py # Metadata for editable_subs
├── prepare_dataset.py # Converts VT-SSum JSON into train/dev/test pairs
├── requirements.txt
└── README.md

yaml
Copy
Edit

---

## 📦 Dataset Preprocessing

We use the VT-SSum dataset as source.  
To convert it into model-ready format:

```bash
python data/prepare_dataset.py
It will generate files like:

bash
Copy
Edit
data/dataset/Formatted/
├── train/
│   ├── sample_0000/
│   │   ├── transcript.txt
│   │   └── reference.srt
🧠 Model Training (T5 Segmenter)
To train your subtitle segmentation model:

bash
Copy
Edit
python Training/train_segmenter.py
This fine-tunes a t5-small or t5-large model to generate .srt-style subtitles from full transcripts.

🧪 Evaluation
bash
Copy
Edit
python evaluation/log_metrics.py
tensorboard --logdir logs
View metrics like ROUGE-1, ROUGE-L, and loss plotted in TensorBoard.

✨ Inference Pipeline
To segment a new transcript (e.g., Media/IACP website.txt):

bash
Copy
Edit
python inference/infer_segmenter.py
This generates segments.json, which then passes through:

bash
Copy
Edit
python inference/format_srt.py
python export/export_srt.py
For styled .ass export (font, color, alignment):

bash
Copy
Edit
python export/export_ass.py
🔧 Editable JSON
Generate a human-editable .json for the future web UI:

bash
Copy
Edit
python generate_metadata.py
✅ requirements.txt
txt
Copy
Edit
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
🧪 Coming Soon
✅ Web editor for collaborative subtitling

✅ Auto style tuning based on speaker emotion

✅ Voice separation and speaker labeling

✅ UI for visual subtitle positioning

📄 License
MIT License.
