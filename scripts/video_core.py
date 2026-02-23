import json
import os
import asyncio
import edge_tts
import numpy as np
from .utils import create_text_image_clip
from .code_render import render_code_to_clip 

try:
    from moviepy.editor import AudioFileClip, concatenate_videoclips, CompositeAudioClip
except ImportError:
    from moviepy import AudioFileClip, concatenate_videoclips, CompositeAudioClip

# --- 1. HÀM TẠO GIỌNG ĐỌC AI ---
async def save_voice(text, output_path, gender="male"):
    voice = "vi-VN-HoaiMyNeural" if gender == "female" else "vi-VN-NamMinhNeural"
    communicate = edge_tts.Communicate(text, voice)
    await communicate.save(output_path)

# --- 2. HÀM TRỘN ÂM THANH ---
def mix_audio(speech_audio_path, duration):
    speech_clip = AudioFileClip(speech_audio_path)
    try:
        asmr_path = "assets/keyboard_asmr.mp3"
        if os.path.exists(asmr_path):
            asmr_clip = AudioFileClip(asmr_path).volumex(0.15).loop(duration=duration)
            return CompositeAudioClip([speech_clip, asmr_clip])
        return speech_clip
    except:
        return speech_clip

# --- 3. HÀM HIỆU ỨNG (TẮT TẠM THỜI ĐỂ FIX LỖI) ---
def apply_zoom(clip, duration):
    # Chỉ bật lại khi render_code_to_clip đã chạy ổn định
    return clip.resize(lambda t: 1 + 0.05 * (t/duration))

# --- 4. HÀM CHÍNH TẠO VIDEO ---
def generate_video_from_script(json_path, output_name, gender="male"):
    if not os.path.exists(json_path):
        print(f"❌ Lỗi: Không tìm thấy file kịch bản tại {json_path}")
        return

    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    raw_title = os.path.basename(json_path).split('.')[0].replace('_', ' ').upper()
    avatar_file = "avatar_female.png" if gender == "female" else "avatar_male.png"
    avatar_path = os.path.join("assets", avatar_file)

    clips = []
    temp_dir = "temp_audio"
    os.makedirs(temp_dir, exist_ok=True)
    os.makedirs("outputs", exist_ok=True)

    for i, scene in enumerate(data):
        print(f"--- 🎬 Đang xử lý phân đoạn {i+1}/{len(data)} ---")
        
        audio_path = os.path.join(temp_dir, f"speech_{i}.mp3")
        asyncio.run(save_voice(scene['speech'], audio_path, gender=gender))
        
        temp_speech_clip = AudioFileClip(audio_path)
        duration = temp_speech_clip.duration
        
        if scene['type'] == 'code':
            # Gọi hàm render đã fix lỗi vạch sọc
            visual_clip = render_code_to_clip(scene.get('content', ''), duration)
            # visual_clip = apply_zoom(visual_clip, duration) # Tạm tắt để fix lỗi hiển thị
            final_audio = mix_audio(audio_path, duration)
        else:
            visual_clip = create_text_image_clip(scene['content'], duration, title=raw_title, avatar_path=avatar_path)
            final_audio = temp_speech_clip
            
        scene_video = visual_clip.set_audio(final_audio)
        clips.append(scene_video)

    print(f"--- 🎥 Đang nối video (Method: CHAIN) ---")
    # Dùng method="chain" để tránh lỗi vạch sọc và tăng tốc độ
    final_video = concatenate_videoclips(clips, method="chain")
    
    # Xuất file cuối cùng
    output_path = "outputs/clip_final.mp4"
    final_video.write_videofile(
        output_path, 
        fps=24, 
        codec="libx264", 
        audio_codec="aac",
        threads=8,            # 8 luồng là tối ưu cho việc ghi file
        preset="ultrafast",   # Cực nhanh để xem kết quả
        ffmpeg_params=["-crf", "22"] 
    )

    # Dọn dẹp tài nguyên
    for clip in clips: clip.close()
    print(f"✅ THÀNH CÔNG! Video tại: {output_path}")