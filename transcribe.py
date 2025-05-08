import os
from openai import OpenAI
from moviepy.video.io.VideoFileClip import VideoFileClip

# === Setup OpenAI client ===
client = OpenAI(api_key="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")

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

# === Helper: Format time ===
def format_timestamp(seconds):
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int((seconds % 1) * 1000)
    return f"{hours:02}:{minutes:02}:{secs:02},{millis:03}"

# === Save filtered SRT ===
srt_path = os.path.join(MEDIA_FOLDER, "output.srt")
with open(srt_path, "w", encoding="utf-8") as srt:
    index = 1
    for seg in transcript.segments:
        # ⛔ Skip segments with no text or very short duration
        if seg.text.strip() == "" or (seg.end - seg.start) < 0.5:
            continue
        # Optional: skip very early segments unless they're meaningful
        if seg.start < 1.0 and len(seg.text.strip()) < 5:
            continue

        srt.write(f"{index}\n")
        srt.write(f"{format_timestamp(seg.start)} --> {format_timestamp(seg.end)}\n")
        srt.write(f"{seg.text.strip()}\n\n")
        index += 1

print("✅ Transcrição concluída! Arquivos salvos em /Media:")
print("📝 transcript.txt")
print("💬 output.srt")
