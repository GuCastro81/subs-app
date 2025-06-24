import os
from dotenv import load_dotenv
from openai import OpenAI
from moviepy.video.io.VideoFileClip import VideoFileClip
import json

# === Load API Key securely ===
load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    raise ValueError("❌ API key not found. Make sure it's set in your .env file.")

client = OpenAI(api_key=api_key)

# === Set paths ===
MEDIA_FOLDER = "Media"
os.makedirs(MEDIA_FOLDER, exist_ok=True)

# === Ask user for input ===
input_path = input("📂 Caminho do seu arquivo de mídia (ex: Media/video.mp4 ou audio.mp3): ").strip()
if not os.path.exists(input_path):
    raise FileNotFoundError(f"❌ Arquivo não encontrado: {input_path}")

language = input("🌍 Código do idioma (ex: en, pt, es) [padrão: en]: ").strip() or "en"

# === Extract audio if necessary ===
ext = os.path.splitext(input_path)[1].lower()
audio_path = os.path.join(MEDIA_FOLDER, "input_audio.wav")

if ext in [".mp4", ".mov", ".avi", ".mkv"]:
    print("🎞️ Extraindo áudio do vídeo...")
    video = VideoFileClip(input_path)
    video.audio.write_audiofile(audio_path, codec="pcm_s16le")
else:
    os.system(f"cp '{input_path}' '{audio_path}'")

# === Whisper API ===
print("🔊 Transcrevendo com Whisper API...")
with open(audio_path, "rb") as f:
    transcript = client.audio.transcriptions.create(
        model="whisper-1",
        file=f,
        response_format="verbose_json",
        language=language
    )

# === Save plain transcript ===
with open(os.path.join(MEDIA_FOLDER, "transcript.txt"), "w", encoding="utf-8") as txt:
    txt.write(transcript.text)

# === Save full segments for formatting later ===
with open(os.path.join(MEDIA_FOLDER, "segments.json"), "w", encoding="utf-8") as segfile:
    json.dump([seg.model_dump() for seg in transcript.segments], segfile, indent=2)

print("✅ Transcrição concluída! Arquivos salvos em /Media:")
print("📝 transcript.txt")
print("🧩 segments.json (for formatting)")
