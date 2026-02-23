import os
import json
from openai import OpenAI
from google import genai 
from dotenv import load_dotenv

load_dotenv()

class VideoBrain:
    def __init__(self, provider=None):
        self.provider = provider or os.getenv("DEFAULT_PROVIDER", "Gemini")
        
    def generate_script(self, topic):
        prompt = f"""
        Bạn là chuyên gia dạy lập trình. Hãy viết kịch bản video khóa học cho chủ đề: "{topic}".
        Yêu cầu bắt buộc:
        1. Chỉ trả về duy nhất định dạng JSON, không có văn bản thừa trước hoặc sau.
        2. Cấu trúc JSON: [ {{"type": "text", "content": "...", "speech": "..."}}, ... ]
        3. Nội dung speech phải cực kỳ chi tiết để đạt tổng thời lượng 1-2 phút.
        """

        try:
            if self.provider == "Gemini":
                client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))
                # Sửa lại cách lấy text từ response của SDK mới
                response = client.models.generate_content(
                    model=os.getenv("GEMINI_MODEL", "gemini-2.0-flash"),
                    contents=prompt
                )
                # Đảm bảo lấy đúng thuộc tính text
                raw_text = response.text if hasattr(response, 'text') else str(response)
                return self._clean_json(raw_text)

            elif self.provider == "Groq":
                client = OpenAI(base_url="https://api.groq.com/openai/v1", api_key=os.getenv("GROQ_API_KEY"))
                response = client.chat.completions.create(
                    model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
                    messages=[{"role": "user", "content": prompt}]
                )
                return self._clean_json(response.choices[0].message.content)

            # ... (Phần Ollama giữ nguyên tương tự Groq)
            
        except Exception as e:
            print(f"💥 Lỗi API tại {self.provider}: {e}")
            raise e

    def _clean_json(self, text):
        if not text:
            raise ValueError("AI trả về chuỗi rỗng, hãy kiểm tra lại API Key hoặc Quota.")

        # Xử lý các đoạn Markdown thừa
        text = text.strip()
        if "```json" in text:
            text = text.split("```json")[1].split("```")[0].strip()
        elif "```" in text:
            text = text.split("```")[1].split("```")[0].strip()
            
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            # Nếu vẫn lỗi, thử tìm vị trí dấu [ đầu tiên và dấu ] cuối cùng
            start = text.find('[')
            end = text.rfind(']') + 1
            if start != -1 and end != 0:
                return json.loads(text[start:end])
            raise ValueError(f"AI không trả về đúng định dạng JSON. Nội dung nhận được: {text[:100]}...")