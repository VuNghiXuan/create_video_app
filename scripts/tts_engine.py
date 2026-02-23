"""tts_engine.py
Dùng Google Translate (gTTS) để tạo giọng đọc tiếng Việt nhanh gọn."""

from gtts import gTTS
import os

def text_to_speech_vi(text, output_path):
    tts = gTTS(text=text, lang='vi')
    tts.save(output_path)
    print(f"✅ Đã tạo audio: {output_path}")

# Test thử: text_to_speech_vi("Chào mừng bạn đến với khóa học code của Vũ", "voice.mp3")