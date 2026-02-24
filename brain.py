import os
import json
import re
from openai import OpenAI
from google import genai 
from google.genai import types # Import thêm để dùng Response Config
from dotenv import load_dotenv

load_dotenv()

class VideoBrain:
    def __init__(self, provider=None):
        self.provider = provider or os.getenv("DEFAULT_PROVIDER", "Gemini")
        
    def generate_script(self, topic):
        # Nâng cấp Prompt: Thêm yêu cầu về ký tự đặc biệt
        # Nâng cấp Prompt: Thêm ràng buộc logic Code-Terminal
        prompt = f"""
            Bạn là chuyên gia thiết kế bài giảng lập trình Python đỉnh cao. Hãy viết kịch bản video cho chủ đề: "{topic}".

            --- YÊU CẦU LOGIC CẤU TRÚC (BẮT BUỘC) ---
            1. Phân cảnh "type": "code":
            - "file_name": Luôn phải có (vd: main.py, loop.py).
            - "content": Phải là mã Python hoàn chỉnh, viết đúng cú pháp để người mới có thể gõ theo.
            - "terminal_output": Phải là kết quả THỰC TẾ khi chạy đoạn "content" trên. Nếu code lỗi, hãy để output là thông báo lỗi của Python.

            2. Phân cảnh "type": "ui_guide":
            - Dùng để giới thiệu bài học hoặc giải thích lý thuyết.
            - "content": Là tóm tắt các ý chính cần nhớ (Bullet points).
            - "file_name": Để mặc định là "DASHBOARD".

            --- YÊU CẦU KỸ THUẬT JSON ---
            - TRẢ VỀ JSON THUẦN TÚY (Lưu ý: Chỉ trả về mảng [ {{...}} ], không có text dẫn chuyện bên ngoài).
            - Xử lý ký tự đặc biệt: Phải escape tất cả dấu ngoặc kép trong code (vd: \"Hello\") để tránh lỗi phân tách JSON.
            - Đảm bảo các trường "content", "file_name", "terminal_output" KHÔNG bao giờ được để null.

            --- PHONG CÁCH GIẢNG DẠY ---
            - Giọng văn: Thân thiện, hài hước, gọi người học là "Vũ" (ví dụ: "Chào Vũ, hôm nay mình cùng xử lý biến nhé!").
            - Ngữ điệu: Nhấn nhá, ngắn gọn, dễ hiểu cho người chưa biết gì về lập trình.

            CẤU TRÚC MẪU:
            [
            {{
                "type": "ui_guide",
                "file_name": "INTRO",
                "content": "Hôm nay ta sẽ học về:\\n- Biến (Variables)\\n- Kiểu dữ liệu\\n- Cách in ra màn hình",
                "speech": "Chào Vũ nhé! Sẵn sàng chưa? Hôm nay mình sẽ làm chủ các biến trong Python cực kỳ đơn giản.",
                "terminal_output": "Ready..."
            }},
            {{
                "type": "code",
                "file_name": "variable.py",
                "content": "age = 25\\nprint(f'Tuổi của Vũ là: {{age}}')",
                "speech": "Đoạn code này mình tạo biến age và in nó ra nhé.",
                "terminal_output": "Tuổi của Vũ là: 25"
            }}
            ]
            """

        try:
            if self.provider == "Gemini":
                client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))
                # Bật chế độ "Response Mime Type" để ép Gemini trả về JSON chuẩn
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
                # Groq cũng hỗ trợ JSON mode
                response = client.chat.completions.create(
                    model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
                    messages=[{"role": "user", "content": prompt}],
                    response_format={"type": "json_object"} if "llama-3" in os.getenv("GROQ_MODEL", "").lower() else None
                )
                return self._clean_json(response.choices[0].message.content)

        except Exception as e:
            print(f"💥 Lỗi API tại {self.provider}: {e}")
            raise e

    def _clean_json(self, text):
        if not text:
            raise ValueError("AI trả về chuỗi rỗng!")

        # 1. Dọn dẹp rác Markdown (nếu có)
        text = text.strip()
        text = re.sub(r'```json\s*|```', '', text)

        try:
            # Parse lần 1
            data = json.loads(text)
        except json.JSONDecodeError:
            # Nếu AI viết dư chữ, dùng regex cắt lấy khối { } hoặc [ ]
            match = re.search(r'(\{.*\}|\[.*\])', text, re.DOTALL)
            if match:
                data = json.loads(match.group(1))
            else:
                raise ValueError("Không tìm thấy cấu trúc JSON!")

        # 2. LOGIC "BÓC VỎ": Đưa mọi thứ về List []
        # Nếu data là Dict (kiểu "kich_ban_video": {...})
        if isinstance(data, dict):
            # Đi sâu vào bên trong để tìm mảng nội dung
            # Cứ thấy key nào chứa 'noi_dung' hoặc 'scenes' thì lấy cái đó
            if "kich_ban_video" in data:
                data = data["kich_ban_video"]
            if "noi_dung" in data:
                data = data["noi_dung"]
            
            # Nếu sau khi bóc vỏ mà vẫn là Dict (kiểu "phan_1": {...}, "phan_2": {...})
            # thì ta chỉ lấy các giá trị bên trong thôi
            if isinstance(data, dict):
                data = list(data.values())

        # Lúc này data chắc chắn là một List chuẩn: [ {scene1}, {scene2} ]
        return data