import os
import json
import re
from openai import OpenAI
from google import genai 
from google.genai import types # Import thêm để dùng Response Config
from dotenv import load_dotenv
import time

load_dotenv()

class VideoBrain:
    def __init__(self, provider=None):
        self.provider = provider or os.getenv("DEFAULT_PROVIDER", "Gemini")
        
    def generate_script(self, topic):
        # Nâng cấp Prompt: Thêm yêu cầu về ký tự đặc biệt
        # Nâng cấp Prompt: Thêm ràng buộc logic Code-Terminal
        prompt = f"""
            Write video script JSON for: "{topic}". 

            --- STYLE ---
            - Tone: Vietnamese, hài hước, thực tế. 
            - Xưng hô: "anh em", "mình". No "Vũ".

            --- SCHEMA ---
            Array of Objects:
            1. "type": "code" | "ui_guide".
            2. "file_name": string.
            3. "content": Code/Bullets (use '\\n'). Max 10 lines.
            4. "speech": Narrator voice.
            5. "highlight_config": [{{"start": s, "end": e, "line": l}}].
            6. "terminal_output": str.
            7. "display_file": (Optional)
            - type: "excel" | "word" | "csv" | "txt"
            - data: 
                + Excel: {{
                    "sheet_name": str, 
                    "values": {{"A1": val}}, 
                    "colors": {{"A1": [R,G,B]}},
                    "viewport": {{"start_col": "A", "start_row": 0}}, 
                    "scroll": bool, 
                    "active_cell": "B2" 
                }}
                + Others: string content.

            --- EXCEL LOGIC (QUAN TRỌNG) ---
            - Cực kỳ quan trọng: "active_cell" và "viewport.start_row" PHẢI khớp với logic trong code "content".
            - Nếu code ghi dữ liệu lớn (VD: 10000 dòng), hãy chọn 1 điểm rơi cụ thể (VD: dòng 105) để hiển thị trong "values" và "active_cell", không liệt kê hết toàn bộ dữ liệu.
            - "scroll" = true CHỈ KHI có sự thay đổi lớn về "start_row" so với scene trước đó (để tạo hiệu ứng trượt).

            --- OUTPUT ---
            - Pure JSON ONLY. No markdown.
            - Format: [ {{...}}, {{...}} ]
            """
                    
        print(f"🎬 Đang lên kịch bản cho chủ đề: {topic} bằng {self.provider}...")
        
        # Gọi hàm generate_content để lấy dữ liệu từ AI
        script_data = self.generate_content(prompt)
        
        if script_data:
            print(f"✅ Đã tạo xong {len(script_data)} phân cảnh!")
            return script_data
        else:
            raise Exception("❌ Không thể tạo kịch bản sau nhiều lần thử lại.")
        

    def generate_content(self, prompt):
        max_retries = 3  # Số lần thử lại tối đa
        retry_delay = 5  # Đợi 5 giây giữa các lần thử

        for attempt in range(max_retries):
            try:
                if self.provider == "Gemini":
                    client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))
                    response = client.models.generate_content(
                        model=os.getenv("GEMINI_MODEL", "gemini-2.0-flash"),
                        contents=prompt,
                        config=types.GenerateContentConfig(
                            response_mime_type="application/json"
                        )
                    )
                    raw_text = response.text if hasattr(response, 'text') else str(response)
                    return self._clean_json(raw_text)

                elif self.provider == "Groq":
                    client = OpenAI(base_url="https://api.groq.com/openai/v1", api_key=os.getenv("GROQ_API_KEY"))
                    response = client.chat.completions.create(
                        model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
                        messages=[{"role": "user", "content": prompt}],
                        response_format={"type": "json_object"} if "llama-3" in os.getenv("GROQ_MODEL", "").lower() else None
                    )
                    return self._clean_json(response.choices[0].message.content)

            except Exception as e:
                # Kiểm tra nếu là lỗi 503 hoặc lỗi nghẽn mạng
                if "503" in str(e) or "overloaded" in str(e).lower():
                    if attempt < max_retries - 1:
                        print(f"⚠️ Server {self.provider} đang quá tải (Lỗi 503). Đang thử lại lần {attempt + 1}/{max_retries}...")
                        time.sleep(retry_delay)
                        continue  # Nhảy lên vòng lặp tiếp theo để thử lại
                
                print(f"💥 Lỗi API tại {self.provider}: {e}")
                raise e
        return None

    def _clean_json(self, text):
        if not text:
            raise ValueError("AI trả về chuỗi rỗng!")

        # Dọn dẹp Markdown
        text = text.strip()
        text = re.sub(r'```json\s*|```', '', text)

        try:
            data = json.loads(text)
        except json.JSONDecodeError:
            match = re.search(r'(\{.*\}|\[.*\])', text, re.DOTALL)
            if match:
                data = json.loads(match.group(1))
            else:
                raise ValueError("Không tìm thấy cấu trúc JSON!")

        # LOGIC "BÓC VỎ" NÂNG CAO
        if isinstance(data, dict):
            # Nếu AI bọc trong các key như 'scenes', 'kich_ban', 'noi_dung'
            for key in ['scenes', 'kich_ban_video', 'noi_dung', 'script']:
                if key in data:
                    data = data[key]
                    break
            
            # Nếu sau khi bóc mà vẫn là Dict, chuyển thành List các values
            if isinstance(data, dict):
                data = list(data.values())

        # Đảm bảo kết quả cuối cùng là mảng []
        return data if isinstance(data, list) else [data]