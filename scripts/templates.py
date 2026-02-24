import textwrap
import re
class FileVisualizer:
    def __init__(self, colors):
        self.colors = colors
        self.excel_green = (33, 115, 70)
        self.word_blue = (43, 87, 154)
        self.txt_gray = (200, 200, 200)

    def draw(self, draw, file_type, data, x=850, y=100, font_title=None, font_content=None):
        if file_type.lower() == 'excel':
            self._draw_excel(draw, data, x, y, font_title, font_content)
        elif file_type.lower() == 'word':
            self._draw_word(draw, data, x, y, font_title, font_content)
        elif file_type.lower() in ['txt', 'csv']:
            self._draw_plain_file(draw, file_type.upper(), data, x, y, font_title, font_content)

    def _draw_excel(self, draw, data, x, y, font_title, font_content):
        # 1. Lấy thông tin Viewport (Nếu AI không trả về thì mình tự tính dựa trên active_cell)
        active_cell = data.get("active_cell", "A1")
        viewport = data.get("viewport", {})
        
        # Logic tự động cuộn: Nếu không có start_row, mình lấy dòng của active_cell trừ đi 2
        match = re.search(r"([A-Z]+)([0-9]+)", active_cell)
        if match:
            curr_row = int(match.group(2))
            start_r_idx = viewport.get("start_row", max(0, curr_row - 3))
        else:
            start_r_idx = viewport.get("start_row", 0)
            
        start_c_idx = 0 # Mặc định bắt đầu từ cột A
        is_scrolling = data.get("scroll", start_r_idx > 0) # Tự động bật scroll nếu row > 0

        # 2. Vẽ khung và Header
        draw.rectangle([x, y-40, x+395, y], fill=self.excel_green) # Nới rộng khung ra 395
        draw.text((x+10, y-30), f"Excel - {data.get('sheet_name', 'Sheet1')}", font=font_title, fill=(255, 255, 255))
        
        values = data.get("values", {})
        cell_colors = data.get("colors", {})

        # 3. Vẽ lưới 5 cột x 8 dòng
        cols, rows = 5, 8
        cell_w, cell_h = 75, 25
        
        for r in range(rows):
            for c in range(cols):
                actual_r = start_r_idx + r
                actual_c = start_c_idx + c
                label = chr(65 + actual_c)
                cell_id = f"{label}{actual_r}"
                
                cx, cy = x + c * cell_w, y + r * cell_h

                if r == 0: # Header cột (A, B, C...)
                    draw.rectangle([cx, cy, cx+cell_w, cy+cell_h], fill=(235, 235, 235), outline=(200, 200, 200))
                    draw.text((cx + 30, cy + 5), label, font=font_content, fill=(0, 0, 0))
                else: # Ô dữ liệu
                    # Tô màu nền
                    bg_raw = cell_colors.get(cell_id, (255, 255, 255))
                    try:
                        bg_color = tuple(int(i) for i in bg_raw) if isinstance(bg_raw, (list, tuple)) else (255, 255, 255)
                    except: bg_color = (255, 255, 255)
                    
                    draw.rectangle([cx, cy, cx+cell_w, cy+cell_h], fill=bg_color, outline=(230, 230, 230))
                    
                    # Vẽ số dòng ở bên trái cột A (cho nó giống thật)
                    if c == 0:
                        draw.text((x - 25, cy + 5), str(actual_r), font=font_content, fill=(150, 150, 150))

                    # Điền giá trị
                    if cell_id in values:
                        draw.text((cx+5, cy+5), str(values[cell_id])[:10], font=font_content, fill=(0, 0, 0))

        # 4. VẼ THANH CUỘN (Đây là chỗ Vũ cần)
        scroll_x = x + (cols * cell_w)
        grid_h = rows * cell_h
        # Máng trượt
        draw.rectangle([scroll_x, y, scroll_x + 15, y + grid_h], fill=(245, 245, 245), outline=(220, 220, 220))
        # Cục kéo (Thumb)
        thumb_h = 50
        # Vị trí cục kéo tỉ lệ thuận với start_row
        max_scroll = 1000 # Giả định tối đa 1000 dòng
        scroll_pos = (start_r_idx / max_scroll) * (grid_h - thumb_h)
        thumb_y = y + min(scroll_pos, grid_h - thumb_h)
        
        draw.rectangle([scroll_x + 2, thumb_y, scroll_x + 13, thumb_y + thumb_h], fill=(180, 180, 180))

        # 5. Tab
        tab_y = y + grid_h
        draw.rectangle([x, tab_y, x + 375, tab_y+25], fill=(250, 250, 250))
        draw.text((x+15, tab_y+5), f"Sheet: {data.get('sheet_name', 'Sheet1')}", font=font_content, fill=self.excel_green)

    

    def _draw_word(self, draw, text, x, y, font_title, font_content):
        # Vẽ Header Word
        draw.rectangle([x, y-40, x+380, y], fill=self.word_blue)
        draw.text((x+10, y-30), "Microsoft Word - Preview", font=font_title, fill=(255, 255, 255))
        
        # Vẽ tờ giấy trắng
        draw.rectangle([x, y, x+380, y+250], fill=(255, 255, 255), outline=(180, 180, 180))
        
        # Vẽ nội dung văn bản (có wrap text)
        lines = textwrap.wrap(str(text), width=35)
        for i, line in enumerate(lines[:8]):
            draw.text((x+20, y+20 + i*25), line, font=font_content, fill=(50, 50, 50))

    def _draw_plain_file(self, draw, label, content, x, y, font_title, font_content):
        # Khung file TXT / CSV
        draw.rectangle([x, y-35, x+380, y], fill=(100, 100, 100))
        draw.text((x+10, y-28), f"File: {label} Viewer", font=font_title, fill=(255, 255, 255))
        
        draw.rectangle([x, y, x+380, y+200], fill=(245, 245, 245), outline=(150, 150, 150))
        
        # Hiện nội dung file
        content_lines = str(content).split('\n')
        for i, line in enumerate(content_lines[:7]):
            draw.text((x+10, y+10 + i*22), line[:45], font=font_content, fill=(0, 0, 0))