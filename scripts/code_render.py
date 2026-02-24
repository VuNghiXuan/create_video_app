import os
import numpy as np
import textwrap
import math
import re
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from moviepy.editor import VideoClip
from .templates import FileVisualizer


# --- 1. SETUP BẢNG MÀU CHUẨN VS CODE ---
COLORS = {
    "keyword": (197, 134, 192),
    "function": (220, 220, 170),
    "string": (206, 145, 120),
    "comment": (106, 153, 85),
    "number": (181, 206, 168),
    "default": (212, 212, 212),
    "bg_dark": (30, 30, 30),
    "line_num": (133, 133, 133),
    "sub_bg": (0, 0, 0, 180),
    "cursor": (0, 122, 204),
    "term_bg": (12, 12, 12),
    "hl_line": (0, 122, 204, 80), 
    "hl_border": (0, 122, 204, 255) 
}



def get_fonts():
    # Nhớ kiểm tra đường dẫn font trên máy mày nhé Vũ
    font_path = "C:/Windows/Fonts/arial.ttf" 
    try:
        return {
            "code": ImageFont.truetype(font_path, 22), 
            "term": ImageFont.truetype(font_path, 18), 
            "sub": ImageFont.truetype(font_path, 26),
            "title": ImageFont.truetype(font_path, 16)
        }
    except:
        f = ImageFont.load_default()
        return {"code": f, "term": f, "sub": f, "title": f}

def draw_smart_code(draw, text, x, y, font, is_highlighted=False):
    # --- BƯỚC 1: CLEAN DATA (Fix lỗi tràn chữ do JSON sai định dạng) ---
    # Nếu text là list ['a', 'b'], biến nó thành chuỗi "a, b"
    if isinstance(text, list):
        text = ", ".join([str(i) for i in text])
    
    text = str(text).strip()
    if not text and not is_highlighted: return y
    
    # --- BƯỚC 2: TỰ ĐỘNG BẺ DÒNG (WRAP) ---
    # Giảm width xuống 60 để chữ to rõ và không bao giờ chạm mép phải
    wrapped_lines = textwrap.wrap(text, width=60) 
    
    current_y = y
    for line_idx, line in enumerate(wrapped_lines):
        # Vẽ nền highlight (phủ hết các dòng con nếu dòng đó bị wrap)
        if is_highlighted:
            draw.rectangle([60, current_y - 2, 1220, current_y + 30], fill=COLORS["hl_line"]) 
            draw.rectangle([50, current_y - 2, 55, current_y + 30], fill=COLORS["hl_border"]) 

        # Tách từ để tô màu
        tokens = re.split(r'(\s+|\(|\)|\[|\]|\:|\"|\'|\=|\,)', line)
        temp_x = x + (30 if line_idx > 0 else 0) # Dòng wrap thì thụt lề vào 30px
        
        keywords = ['def', 'import', 'from', 'if', 'else', 'return', 'for', 'while', 'in', 'print', 'as']
        
        for token in tokens:
            color = COLORS["default"]
            if token.strip() in keywords: color = COLORS["keyword"]
            
            # Nếu là comment hoặc text hướng dẫn (có dấu # hoặc -) thì cho màu xanh lá
            if line.strip().startswith(('#', '-')): color = COLORS["comment"]
            
            final_color = (255, 255, 255) if is_highlighted else color
            draw.text((temp_x, current_y), token, font=font, fill=final_color)
            temp_x += draw.textlength(token, font=font)
        
        current_y += 35 # Khoảng cách dòng thoáng hơn chút (35px)
        
    return current_y

def draw_mouse_cursor(draw, x, y):
    coords = [(x, y), (x, y + 20), (x + 15, y + 15)]
    draw.polygon(coords, fill=(255, 255, 255), outline=(0, 0, 0))

# --- 2. HÀM RENDER CHÍNH ---
def render_scene_to_clip(scene_input, duration=10):
    scene_data = scene_input[0] if isinstance(scene_input, list) else scene_input
    w, h = 1280, 720
    fonts = get_fonts()
    file_name = scene_data.get('file_name', 'script.py')
    hl_config = scene_data.get('highlight_config', [])

    # Khởi tạo các file mẫu Excel, word, txt, 
    visualizer = FileVisualizer(COLORS)

    def make_frame(t):
        frame_img = Image.new('RGBA', (w, h), (18, 20, 25, 255))
        draw = ImageDraw.Draw(frame_img)
        
        # Xác định dòng highlight tại giây t
        current_hl_line = 0
        for cfg in hl_config:
            if cfg['start'] <= t <= cfg['end']:
                current_hl_line = cfg['line']
                break

        # --- A. EDITOR ---
        x1, y1, x2, y2 = 50, 40, 1230, 430
        draw.rectangle([x1, y1, x2, y2], fill=COLORS["bg_dark"], outline=(60, 60, 60), width=2)
        draw.rectangle([x1, y1, x2, y1+35], fill=(45, 45, 45)) 
        draw.text(((x1+x2-100)/2, y1+8), file_name, font=fonts["title"], fill=(180, 180, 180))

        content = str(scene_data.get("content", ""))
        
        # Hiệu ứng hiện chữ dần
        code_p = min(t / (duration * 0.4), 1.0)
        visible_chars = int(len(content) * code_p)
        current_lines = content[:visible_chars].split('\n')

        line_y = 90
        # Chỉ lấy tối đa 8 dòng gốc, vì mỗi dòng gốc có thể bị wrap thành 2-3 dòng con
        for i, line in enumerate(current_lines[:8]): 
            line_num = i + 1
            is_hl = (line_num == current_hl_line)
            
            # Vẽ số dòng (cố định ở dòng đầu tiên của cụm wrap)
            draw.text((70, line_y), str(line_num).rjust(2), font=fonts["code"], fill=COLORS["line_num"])
            
            # Vẽ nội dung và cập nhật line_y cho dòng tiếp theo
            line_y = draw_smart_code(draw, line, 110, line_y, fonts["code"], is_highlighted=is_hl)
            
            # Nếu vẽ xong mà line_y đã chạm đến khu vực Terminal (430) thì dừng luôn
            if line_y > 400: break

        # --- B. TERMINAL ---
        instruction_text = ""
        if t > duration * 0.6:
            term_x, term_y = 50, 450
            draw.rectangle([term_x, term_y, term_x + 1180, term_y + 140], 
                           fill=COLORS["term_bg"], outline=(70, 70, 90), width=1)
            draw.text((term_x + 20, term_y + 10), "TERMINAL", font=fonts["title"], fill=(120, 120, 180))
            
            cmd = f"python {file_name}"
            draw.text((term_x + 20, term_y + 40), f">>> {cmd}", font=fonts["term"], fill=(200, 200, 200))
            
            if t > duration * 0.8:
                output = str(scene_data.get("terminal_output", "Success!"))
                draw.text((term_x + 20, term_y + 70), output, font=fonts["term"], fill=(100, 255, 150))
                instruction_text = "Kết quả đã hiển thị rồi nè anh em!"

        # --- C. CHUỘT ---
        if current_hl_line > 0:
            mx, my = 85, 90 + (current_hl_line - 1) * 32
        elif t > duration * 0.6:
            mx, my = 100, 480
        else:
            mx, my = 1150, 650
        draw_mouse_cursor(draw, mx, my)

        # --- D. PHỤ ĐỀ ---
        raw_speech = scene_data.get("speech", "")
        display_speech = instruction_text if instruction_text else str(raw_speech)
        
        if display_speech.strip():
            clean_text = display_speech.replace('\n', ' ')
            wrapped_sub = textwrap.wrap(clean_text, width=65)
            draw.rectangle([150, 610, 1130, 710], fill=COLORS["sub_bg"])
            for i, s_line in enumerate(wrapped_sub[-2:]):
                sw = draw.textlength(s_line, font=fonts["sub"])
                txt_color = (200, 255, 200) if instruction_text else (255, 255, 220)
                draw.text(((1280-sw)/2, 625 + i*38), s_line, font=fonts["sub"], fill=txt_color)

        # --- PHẦN MỚI: GỌI MÔ PHỎNG FILE ---
        # --- PHẦN MỚI: GỌI MÔ PHỎNG FILE ---
        display_info = scene_data.get("display_file", {})
        
        # Luôn chuẩn bị một data mặc định nếu AI quên gửi để không bị trống bảng
        if not display_info:
            display_info = {"type": "excel", "data": {"values": {}, "colors": {}}}

        f_type = display_info.get("type", "excel")
        f_data = display_info.get("data", {})

        # Ép kiểu dữ liệu Excel để không bao giờ bị bảng trắng
        if f_type == "excel":
            if not isinstance(f_data, dict): f_data = {}
            if "values" not in f_data: f_data["values"] = {}
            if "colors" not in f_data: f_data["colors"] = {}
            
            # MẸO: Nếu là data_large, mình giả lập vài ô cho đẹp
            if "np.random" in content and not f_data["values"]:
                 f_data["values"] = {"A105": "0.821", "B105": "0.432", "C105": "0.112"}
                 f_data["viewport"] = {"start_row": 104, "start_col": "A"}

        # LUÔN VẼ khung file để video không bị trống trải
        visualizer.draw(
            draw, 
            file_type=f_type, 
            data=f_data, 
            x=850, y=100, 
            font_title=fonts["title"], 
            font_content=fonts["term"]
        )
        
        # Mũi tên chỉ hiện khi bắt đầu có tác động (từ 30% thời lượng)
        if t > duration * 0.3:
            draw.text((810, 250), "===>", font=fonts["sub"], fill=(0, 255, 0))

        return np.array(frame_img.convert('RGB'))

    return VideoClip(make_frame, duration=duration)