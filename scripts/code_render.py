import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from pygments.lexers import PythonLexer
from pygments.formatter import Formatter
from pygments.styles import get_style_by_name
from moviepy.editor import VideoClip

# --- 1. FIX LỖI THƯ VIỆN PIL ---
import PIL.Image
if not hasattr(PIL.Image, 'ANTIALIAS'):
    setattr(PIL.Image, 'ANTIALIAS', PIL.Image.Resampling.LANCZOS)

# --- 2. ĐỊNH DẠNG MÀU CHỮ ---
class ImageColorFormatter(Formatter):
    def __init__(self):
        super().__init__(style='monokai')
        self.style_obj = get_style_by_name('monokai')
        
    def format(self, tokensource, outfile):
        results = []
        for token, value in tokensource:
            style_attr = self.style_obj.style_for_token(token)
            color = style_attr['color'] or "FFFFFF"
            rgb = tuple(int(color[i:i+2], 16) for i in (0, 2, 4))
            if sum(rgb) < 120: rgb = (220, 220, 220)
            results.append((value, rgb))
        return results

# --- 3. HÀM RENDER VIDEO ---
def render_code_to_clip(code_text, duration, fps=24):
    w, h = 1280, 720
    
    try:
        # Sử dụng Arial cho ổn định tiếng Việt
        font_path = "C:/Windows/Fonts/arial.ttf" 
        font = ImageFont.truetype(font_path, 24)
        font_small = ImageFont.truetype(font_path, 18)
    except:
        font = ImageFont.load_default()
        font_small = font

    formatter = ImageColorFormatter()
    token_data = formatter.format(PythonLexer().get_tokens(str(code_text)), None)
    
    all_chars = []
    v_x1, v_y1, v_x2, v_y2 = 120, 100, 1160, 620
    sidebar_w, line_num_w = 60, 50
    start_x, start_y = v_x1 + sidebar_w + line_num_w + 20, v_y1 + 65
    curr_x, curr_y = start_x, start_y

    for text, rgb in token_data:
        for char in text:
            if char == '\n':
                curr_x, curr_y = start_x, curr_y + 38
            else:
                if curr_x > v_x2 - 40: curr_x, curr_y = start_x, curr_y + 38
                all_chars.append({'char': char, 'pos': (curr_x, curr_y), 'color': rgb})
                curr_x += font.getlength(char)

    def make_frame(t):
        frame_img = Image.new('RGB', (w, h), (15, 17, 26))
        draw = ImageDraw.Draw(frame_img)
        
        # Vẽ giao diện Editor
        draw.rectangle([v_x1+10, v_y1+10, v_x2+10, v_y2+10], fill=(5, 5, 10))
        draw.rectangle([v_x1, v_y1, v_x2, v_y2], fill=(23, 25, 33)) 
        draw.rectangle([v_x1, v_y1, v_x2, v_y1 + 40], fill=(33, 37, 43)) 
        
        file_label = "main.py"
        label_w = draw.textlength(file_label, font=font_small)
        draw.text(((v_x1+v_x2-label_w)/2, v_y1+10), file_label, font=font_small, fill=(100, 105, 120))
        for i, col in enumerate([(255, 95, 87), (255, 189, 46), (40, 201, 64)]):
            draw.ellipse([v_x1+15+(i*22), v_y1+12, v_x1+27+(i*22), v_y1+24], fill=col)

        draw.rectangle([v_x1, v_y1 + 40, v_x1 + sidebar_w, v_y2], fill=(33, 37, 43)) 
        for i in range(code_text.count('\n') + 1):
            l_y = start_y + (i * 38)
            if l_y < v_y2 - 20:
                draw.text((v_x1 + sidebar_w + 12, l_y), str(i+1).rjust(2), font=font_small, fill=(75, 80, 100))

        # --- LOGIC TĂNG TỐC CỰC ĐẠI ---
        # Ép gõ xong khi clip mới chạy được 30% thời gian (ví dụ clip 10s thì 3s là gõ xong)
        typing_end_time = duration * 0.3 
        
        if t >= typing_end_time:
            progress = 1.0
        else:
            # Gõ cực nhanh theo kiểu Linear nhưng kết thúc sớm
            progress = t / typing_end_time
        
        num_visible = int(progress * len(all_chars))
        
        for i in range(num_visible):
            item = all_chars[i]
            if item['pos'][1] < v_y2 - 20:
                draw.text(item['pos'], item['char'], font=font, fill=item['color'])

        # Vẽ con trỏ
        if num_visible < len(all_chars):
            p = all_chars[num_visible]['pos']
            if int(t * 8) % 2 == 0: # Con trỏ nháy cực nhanh
                draw.rectangle([p[0], p[1], p[0]+2, p[1]+28], fill=(0, 255, 255))
        
        return np.array(frame_img).astype('uint8')

    return VideoClip(make_frame, duration=duration)