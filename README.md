🎓 AI Coding Course Generator
Hệ thống tự động chuyển đổi kịch bản JSON thành video bài giảng lập trình chuyên nghiệp với giao diện mô phỏng Visual Studio Code và giảng viên AI.

📁 Cấu trúc thư mục
assets/: Chứa hình ảnh nhân vật giảng viên (lecturer.png, avatar_male.png,...).

fonts/: Chứa các font chữ lập trình (Consolas) để render giao diện code.

inputs/: Nơi chứa các file kịch bản JSON (ví dụ: script_moi.json).

outputs/: Video thành phẩm sau khi render (.mp4).

scripts/: Các module xử lý lõi (Render code, TTS, Video Core).

main.py: File thực thi chính của chương trình.

🚀 Tính năng chính
VS Code Simulation: Mô phỏng màn hình soạn thảo với đầy đủ Line Numbers và Syntax Highlighting.

Dynamic Avatar: Giảng viên AI có hiệu ứng nhún nhảy (bobbing) và mấp máy môi theo lời thoại.

Smart Timing: Tự động ngắt nghỉ khi chạy chữ dựa trên dấu câu (dấu chấm, dấu phẩy) để tăng trải nghiệm học.

Terminal Execution: Mô phỏng quá trình chạy code và hiển thị kết quả ở Terminal phía dưới.

🛠 Cài đặt
Trước tiên, hãy đảm bảo mày đã cài đặt các thư viện cần thiết:

Bash
pip install -r requirements.txt
Lưu ý: Yêu cầu Python 3.8+ và ImageMagick (nếu dùng MoviePy).

📖 Cách sử dụng
Chuẩn bị kịch bản trong thư mục inputs/ dưới định dạng JSON.

Cấu hình môi trường trong file .env (nếu có).

Chạy lệnh render:

Bash
python main.py
📝 Định dạng kịch bản (JSON)
Mỗi phân cảnh trong video được định nghĩa như sau:

JSON
{
  "type": "code",
  "file_name": "hello.py",
  "content": "print('Chào Vũ!')",
  "speech": "Bây giờ mình sẽ in ra màn hình dòng chữ Chào Vũ nhé.",
  "terminal_output": "Chào Vũ!"
}
⚖️ License
Dự án được phát triển bởi Vũ. Vui lòng không re-up khi chưa xin phép!