from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
import os
import textwrap

try:
    from moviepy.editor import ImageClip
except ImportError:
    from moviepy import ImageClip

def create_pro_slide(text, duration, title="KHÓA HỌC CỦA VŨ", avatar_path="assets/avatar.png"):
    w, h = 1280, 720
    # Nền tối công nghệ
    base = Image.new('RGB', (w, h), (15, 15, 25))
    draw = ImageDraw.Draw(base)
    
    # Hiệu ứng decor
    draw.ellipse([900, -100, 1400, 400], fill=(35, 35, 70))
    draw.ellipse([-100, 600, 300, 900], fill=(20, 40, 80))
    
    # Avatar giảng viên
    try:
        if os.path.exists(avatar_path):
            avatar = Image.open(avatar_path).convert("RGBA")
            avatar = avatar.resize((180, 180))
            mask = Image.new('L', (180, 180), 0)
            ImageDraw.Draw(mask).ellipse((0, 0, 180, 180), fill=255)
            base.paste(avatar, (50, 480), mask)
            # Vẽ viền cho avatar
            draw.ellipse((48, 478, 232, 662), outline=(0, 200, 255), width=3)
    except: pass

    # Font chữ (Vũ đảm bảo có file arial.ttf trong thư mục hoặc đổi tên font hệ thống)
    try:
        font_title = ImageFont.truetype("arial.ttf", 35)
        font_content = ImageFont.truetype("arial.ttf", 50)
        font_name = ImageFont.truetype("arial.ttf", 25)
    except:
        font_title = font_content = font_name = ImageFont.load_default()

    # Vẽ Tên giảng viên dưới ảnh
    draw.text((65, 670), "Thanh Vũ AI", font=font_name, fill=(200, 200, 200))

    # Vẽ Title lấy từ Prompt
    draw.text((50, 40), title.upper(), font=font_title, fill=(0, 200, 255))
    draw.line((50, 90, 500, 90), fill=(0, 200, 255), width=2)

    # Vẽ nội dung bài giảng
    lines = textwrap.wrap(text, width=40)
    y_text = 180
    for line in lines:
        draw.text((100, y_text), line, font=font_content, fill=(255, 255, 255))
        y_text += 70

    return np.array(base)

# def create_text_image_clip(text, duration, title):
#     # Chuyển frame ảnh từ Pillow sang Clip của MoviePy
#     frame = create_pro_slide(text, duration, title)
#     return ImageClip(frame).set_duration(duration)

def create_text_image_clip(text, duration, title, avatar_path):
    # Sử dụng avatar_path được truyền từ video_core sang
    frame = create_pro_slide(text, duration, title, avatar_path=avatar_path)
    return ImageClip(frame).set_duration(duration)