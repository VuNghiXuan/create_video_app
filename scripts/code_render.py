import os
import numpy as np
import textwrap
import math
import re
from PIL import Image, ImageDraw, ImageFont
from moviepy.editor import VideoClip

# --- 1. SETUP BẢNG MÀU VS CODE (THEME DARK+) ---
COLORS = {
    "keyword": (197, 134, 192),  # Tím
    "function": (220, 220, 170), # Vàng
    "string": (206, 145, 120),   # Cam đất
    "comment": (106, 153, 85),   # Xanh lá
    "number": (181, 206, 168),   # Xanh nhạt
    "default": (212, 212, 212),  # Trắng xám
    "bg_dark": (30, 30, 30),     # Nền Editor
    "line_num": (133, 133, 133), # Số dòng
    "sub_bg": (0, 0, 0, 160)     # Nền phụ đề
}

def get_fonts():
    try:
        paths = {
            "mono": "C:/Windows/Fonts/consola.ttf",
            "reg": "C:/Windows/Fonts/arial.ttf",
            "bold": "C:/Windows/Fonts/arialbd.ttf"
        }
        return {
            "mono": ImageFont.truetype(paths["mono"], 24),
            "small": ImageFont.truetype(paths["reg"], 18),
            "bold": ImageFont.truetype(paths["bold"], 40),
            "reg": ImageFont.truetype(paths["reg"], 28)
        }
    except:
        f = ImageFont.load_default()
        return {"mono": f, "small": f, "bold": f, "reg": f}

# --- 2. HÀM TÍNH TOÁN TIẾN TRÌNH CÓ NGẮT NGHỈ (CHỐNG LỖI) ---
def get_progress_with_pauses(t, duration, text):
    if not text or text == "None": return 0
    pause_chars = ['.', '!', '?', ',', ':']
    total_len = len(text)
    
    # 85% thời gian để hiện chữ, 15% để dừng lại cho người xem ngấm
    active_time = duration * 0.85
    if t >= active_time: return total_len
    
    raw_progress = t / active_time
    # Hàm pow giúp chữ chạy nhanh lúc đầu và chậm dần về cuối (nhấn nhá)
    smooth_progress = math.pow(raw_progress, 0.8)
    
    curr_idx = int(smooth_progress * total_len)
    
    # Nếu gặp dấu câu, khựng lại một chút (giữ nguyên index cũ)
    if curr_idx < total_len and text[curr_idx] in pause_chars:
        return curr_idx
    return curr_idx

# --- 3. HÀM TÔ MÀU CÚ PHÁP & VẼ KHUNG ---
def draw_highlighted_code(draw, text, x, y, font):
    if not text: return
    tokens = re.split(r'(\s+|\(|\)|\[|\]|\:|\"|\'|\=|\,)', text)
    curr_x = x
    keywords = ['def', 'import', 'from', 'if', 'else', 'return', 'for', 'while', 'in', 'as', 'with', 'print', 'f']
    
    for token in tokens:
        if not token: continue
        color = COLORS["default"]
        if token.strip() in keywords: color = COLORS["keyword"]
        elif token.startswith(('"', "'")) or token.endswith(('"', "'")): color = COLORS["string"]
        elif token.isnumeric(): color = COLORS["number"]
        
        draw.text((curr_x, y), token, font=font, fill=color)
        curr_x += draw.textlength(token, font=font)

def draw_window_frame(draw, x1, y1, x2, y2, title="Visual Studio Code"):
    draw.rectangle([x1+5, y1+5, x2+5, y2+5], fill=(10, 10, 10))
    draw.rectangle([x1, y1, x2, y2], fill=COLORS["bg_dark"], outline=(60, 60, 60), width=1)
    draw.rectangle([x1, y1, x2, y1+35], fill=(50, 50, 50))
    for i, col in enumerate([(255, 95, 87), (255, 189, 46), (40, 201, 64)]):
        draw.ellipse([x1+10+(i*20), y1+10, x1+22+(i*20), y1+22], fill=col)
    fonts = get_fonts()
    draw.text((x1 + 80, y1 + 8), title, font=fonts["small"], fill=(200, 200, 200))

# --- 4. HÀM RENDER CHÍNH ---
def render_scene_to_clip(scene_input, duration=10):
    if isinstance(scene_input, list):
        scene_data = scene_input[0] if len(scene_input) > 0 else {}
    else:
        scene_data = scene_input if scene_input is not None else {}

    w, h = 1280, 720
    stype = scene_data.get("type", "code")
    speech_text = str(scene_data.get("speech", ""))
    fonts = get_fonts()

    def make_frame(t):
        frame_img = Image.new('RGB', (w, h), (15, 17, 26))
        draw = ImageDraw.Draw(frame_img)
        
        # --- A. AVATAR ĐỘNG ---
        avatar_path = "assets/lecturer.png"
        bobbing_y = math.sin(t * 3) * 8
        if os.path.exists(avatar_path):
            with Image.open(avatar_path).convert("RGBA") as avt:
                avt.thumbnail((160, 160))
                frame_img.paste(avt, (1100, int(560 + bobbing_y)), avt)
        
        # --- B. SUBTITLES (LỜI THOẠI CHẠY CHỮ) ---
        if speech_text:
            chars_show = get_progress_with_pauses(t, duration, speech_text)
            sub_lines = textwrap.wrap(speech_text[:chars_show], width=70)
            # Vẽ nền mờ cho sub
            draw.rectangle([150, 620, 1030, 710], fill=(0, 0, 0, 150))
            for i, line in enumerate(sub_lines):
                draw.text((170, 630 + i*30), line, font=fonts["reg"], fill=(255, 255, 200))

        # --- C. NỘI DUNG EDITOR ---
        if stype == "code":
            content = str(scene_data.get("content", ""))
            file_name = str(scene_data.get("file_name", "main.py"))
            draw_window_frame(draw, 50, 40, 1050, 430, title=file_name)
            
            # Code chạy nhanh hơn speech một chút (60% duration đầu)
            code_chars = int(len(content) * min(t / (duration * 0.6), 1.0))
            lines = content[:code_chars].split('\n')
            for i, line in enumerate(lines):
                draw.text((65, 90 + i*35), str(i+1).rjust(2), font=fonts["mono"], fill=COLORS["line_num"])
                draw_highlighted_code(draw, line, 110, 90 + i*35, fonts["mono"])

            # Terminal xuất hiện sau khi gõ xong
            if t > duration * 0.7:
                term_y = 445
                draw.rectangle([50, term_y, 1050, 600], fill=(5, 5, 10), outline=(50, 50, 60))
                draw.text((70, term_y+10), f"PS C:\\Users\\Vũ> python {file_name}", font=fonts["mono"], fill=(200, 200, 200))
                if t > duration * 0.85:
                    out = str(scene_data.get("terminal_output", "Done."))
                    draw.text((70, term_y+45), f">> {out}", font=fonts["mono"], fill=(80, 250, 120))

        elif stype == "ui_guide":
            guide_text = str(scene_data.get("content", ""))
            draw_window_frame(draw, 80, 60, 1050, 600, title="Learning Dashboard")
            draw.text((120, 120), "BÀI HỌC HÔM NAY:", font=fonts["bold"], fill=(0, 255, 255))
            
            g_chars = get_progress_with_pauses(t, duration, guide_content := guide_text)
            wrapped_g = textwrap.wrap(guide_content[:g_chars], width=45)
            for i, wl in enumerate(wrapped_g):
                draw.text((120, 200 + i*45), wl, font=fonts["reg"], fill=(255, 255, 255))

        return np.array(frame_img)

    return VideoClip(make_frame, duration=duration)