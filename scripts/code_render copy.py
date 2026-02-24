import os
import numpy as np
import textwrap
import math
import re
from PIL import Image, ImageDraw, ImageFont
from moviepy.editor import VideoClip

# --- 1. SETUP BẢNG MÀU VS CODE ---
COLORS = {
    "keyword": (197, 134, 192),  # Tím
    "function": (220, 220, 170), # Vàng
    "string": (206, 145, 120),   # Cam đất
    "comment": (106, 153, 85),   # Xanh lá
    "number": (181, 206, 168),   # Xanh nhạt
    "default": (212, 212, 212),  # Trắng xám
    "bg_dark": (30, 30, 30),     # Nền Editor
    "line_num": (133, 133, 133)  # Số dòng
}

def get_fonts():
    try:
        # Đường dẫn font chuẩn Windows, mày check lại nếu dùng MacOS/Linux nhé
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

# --- 2. HÀM TÔ MÀU CÚ PHÁP ---
def draw_highlighted_code(draw, text, x, y, font):
    if not text: return
    # Tách từ dựa trên khoảng trắng và ký tự đặc biệt
    tokens = re.split(r'(\s+|\(|\)|\[|\]|\:|\"|\'|\=|\,)', text)
    curr_x = x
    keywords = ['def', 'import', 'from', 'if', 'else', 'return', 'for', 'while', 'in', 'as', 'with', 'print']
    
    for token in tokens:
        if not token: continue
        color = COLORS["default"]
        if token.strip() in keywords:
            color = COLORS["keyword"]
        elif token.startswith(('"', "'")) or token.endswith(('"', "'")):
            color = COLORS["string"]
        elif token.isnumeric():
            color = COLORS["number"]
        
        draw.text((curr_x, y), token, font=font, fill=color)
        curr_x += draw.textlength(token, font=font)

# --- 3. HÀM VẼ KHUNG CỬA SỔ ---
def draw_window_frame(draw, x1, y1, x2, y2, title="Visual Studio Code"):
    # Đổ bóng và nền
    draw.rectangle([x1+5, y1+5, x2+5, y2+5], fill=(10, 10, 10))
    draw.rectangle([x1, y1, x2, y2], fill=COLORS["bg_dark"], outline=(60, 60, 60), width=1)
    # Thanh tiêu đề
    draw.rectangle([x1, y1, x2, y1+35], fill=(50, 50, 50))
    # Nút bấm giả lập
    for i, col in enumerate([(255, 95, 87), (255, 189, 46), (40, 201, 64)]):
        draw.ellipse([x1+10+(i*20), y1+10, x1+22+(i*20), y1+22], fill=col)
    
    fonts = get_fonts()
    title_w = draw.textlength(title, font=fonts["small"])
    draw.text(((x1+x2-title_w)/2, y1+8), title, font=fonts["small"], fill=(200, 200, 200))

# --- 4. HÀM RENDER CHÍNH (ĐÃ FIX LỖI NONETYPE) ---
def render_scene_to_clip(scene_input, duration=10):
    # Xử lý đầu vào JSON an toàn
    if isinstance(scene_input, list):
        scene_data = scene_input[0] if len(scene_input) > 0 else {}
    else:
        scene_data = scene_input if scene_input is not None else {}

    w, h = 1280, 720
    stype = scene_data.get("type", "code")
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
        
        # --- B. XỬ LÝ NỘI DUNG THEO LOẠI CẢNH ---
        if stype == "code":
            # Lấy dữ liệu an toàn, tránh NoneType
            content = str(scene_data.get("content", ""))
            file_name = str(scene_data.get("file_name", "script.py"))
            
            draw_window_frame(draw, 50, 40, 1050, 450, title=file_name)
            
            # Hiệu ứng gõ chữ
            chars_to_show = int(len(content) * min(t / (duration * 0.75), 1.0))
            visible_text = content[:chars_to_show]
            lines = visible_text.split('\n')

            y_ptr = 100
            for i, line in enumerate(lines):
                # Vẽ số dòng
                draw.text((65, y_ptr), str(i + 1).rjust(2), font=fonts["mono"], fill=COLORS["line_num"])
                # Vẽ code highlight
                draw_highlighted_code(draw, line, 110, y_ptr, fonts["mono"])
                y_ptr += 35
                if y_ptr > 420: break

            # Terminal
            term_y = 470
            draw.rectangle([50, term_y, 1050, 680], fill=(5, 5, 10), outline=(50, 50, 60))
            if t > duration * 0.8:
                draw.text((75, term_y+15), f"PS C:\\Users\\Vũ> python {file_name}", font=fonts["mono"], fill=(200, 200, 200))
                if t > duration * 0.9:
                    out = str(scene_data.get("terminal_output", "Process finished."))
                    draw.text((75, term_y+50), f">> {out}", font=fonts["mono"], fill=(80, 250, 120))

        elif stype == "ui_guide":
            content = str(scene_data.get("content", "No content provided"))
            draw_window_frame(draw, 80, 60, 1050, 660, title="Hướng dẫn bài giảng")
            draw.text((120, 120), "VIDEO BÀI GIẢNG", font=fonts["bold"], fill=(0, 255, 255))
            
            # Tự động xuống dòng cho văn bản hướng dẫn
            wrapped_lines = textwrap.wrap(content, width=45)
            y_ptr = 200
            for wl in wrapped_lines:
                draw.text((120, y_ptr), wl, font=fonts["reg"], fill=(255, 255, 255))
                y_ptr += 45

        return np.array(frame_img)

    return VideoClip(make_frame, duration=duration)