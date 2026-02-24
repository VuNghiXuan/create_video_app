import json
import os
import asyncio
import edge_tts
import numpy as np
from .utils import create_text_image_clip
# SỬA DÒNG NÀY: Import đúng tên hàm vạn năng đã nâng cấp
from .code_render import render_scene_to_clip 

try:
    from moviepy.editor import AudioFileClip, concatenate_videoclips, CompositeAudioClip
except ImportError:
    from moviepy import AudioFileClip, concatenate_videoclips, CompositeAudioClip

# --- 1. HÀM TẠO GIỌNG ĐỌC AI (Giữ nguyên) ---
async def save_voice(text, output_path, gender="male"):
    voice = "vi-VN-HoaiMyNeural" if gender == "female" else "vi-VN-NamMinhNeural"
    communicate = edge_tts.Communicate(text, voice)
    await communicate.save(output_path)

# --- 2. HÀM TRỘN ÂM THANH (Giữ nguyên) ---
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

# --- 3. HÀM CHÍNH TẠO VIDEO (NÂNG CẤP) ---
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

    for i, scene in enumerate(data):
        print(f"--- 🎬 Đang xử lý phân đoạn {i+1}/{len(data)} [Type: {scene['type']}] ---")
        
        # 1. Tạo âm thanh trước để lấy duration
        audio_path = os.path.join(temp_dir, f"speech_{i}.mp3")
        asyncio.run(save_voice(scene['speech'], audio_path, gender=gender))
        
        temp_speech_clip = AudioFileClip(audio_path)
        duration = temp_speech_clip.duration + 0.5 # Bù thêm 0.5s cho mượt
        
        # 2. Render hình ảnh dựa trên Type (Code / UI_Guide / Image)
        # TRƯỜNG HỢP: Code HOẶC UI_Guide HOẶC Image_Only
        if scene['type'] in ['code', 'ui_guide', 'image_only']:
            # Truyền nguyên cục scene vào để hàm vạn năng tự bóc tách dữ liệu
            visual_clip = render_scene_to_clip(scene, duration)
            
            # Chỉ trộn ASMR bàn phím nếu là cảnh gõ code
            if scene['type'] == 'code':
                final_audio = mix_audio(audio_path, duration)
            else:
                final_audio = temp_speech_clip
        
        # TRƯỜNG HỢP: Các scene mặc định khác (nếu có)
        else:
            visual_clip = create_text_image_clip(scene['content'], duration, title=raw_title, avatar_path=avatar_path)
            final_audio = temp_speech_clip
            
        scene_video = visual_clip.set_audio(final_audio)
        clips.append(scene_video)

    print(f"--- 🎥 Đang nối video tổng hợp ---")
    final_video = concatenate_videoclips(clips, method="chain")
    
    # Xuất file cuối cùng theo output_name truyền từ UI
    final_video.write_videofile(
        output_name, 
        fps=24, 
        codec="libx264", 
        audio_codec="aac",
        threads=8,
        preset="ultrafast"
    )

    # Dọn dẹp
    for clip in clips: clip.close()
    print(f"✅ THÀNH CÔNG! Video tại: {output_name}")