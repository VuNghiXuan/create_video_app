prompt = f"""
            Bạn là đạo diễn kịch bản Python thực thụ. Hãy viết kịch bản JSON cho video: "{topic}".

            --- PHONG CÁCH ---
            - Xưng hô "anh em", "mình", "chúng ta". Giọng thực tế, hài hước, không dùng tên riêng.

            --- CẤU TRÚC PHÂN CẢNH (SCHEMA) ---
            Mỗi phân cảnh là 1 Object với các tham số:
            1. "type": "code" (viết mã) hoặc "ui_guide" (lý thuyết).
            2. "file_name": Tên file đang code.
            3. "content": Nội dung (Mã Python hoặc bullet points). Dùng '\\n' để xuống dòng.
            4. "speech": Lời bình luận (giọng đọc).
            5. "highlight_config": [{{"start": s, "end": e, "line": l}}].
            6. "terminal_output": Kết quả chạy code.

            --- THAM SỐ LINH ĐỘNG: "display_file" ---
            Dùng tham số này khi cần minh họa tệp tin. Cấu trúc tùy biến theo loại file:

            A. Nếu là "excel":
            - "type": "excel"
            - "data": 
                + "sheet_name": Tên sheet hiện tại (VD: "Data_Sells").
                + "values": {{"A1": "Value", "B2": 100}} (Dữ liệu hiển thị).
                + "colors": {{"A1": [R, G, B]}} (Màu nền ô, VD: [255, 255, 0] cho màu vàng).

            B. Nếu là "word", "csv", "txt":
            - "type": "word" | "csv" | "txt"
            - "data": "Chuỗi nội dung văn bản bên trong file".

            --- YÊU CẦU LOGIC BẮT BUỘC ---
            - Sự nhất quán: Nếu code trong "content" viết `sheet.name = 'Kế Toán'`, thì "display_file" > "data" > "sheet_name" PHẢI LÀ 'Kế Toán'.
            - Sự đồng bộ: Nếu code có `color = (255, 0, 0)`, thì "colors" trong Excel phải có giá trị tương ứng.
            - Giới hạn: Code không quá 10 dòng để tránh tràn khung hình.
            
            --- YÊU CẦU ĐỊNH DẠNG (QUAN TRỌNG NHẤT) ---
            Hãy đảm bảo JSON hợp lệ, bắt đầu bằng [ và kết thúc bằng ]. 
            TUYỆT ĐỐI KHÔNG CÓ TEXT RÁC, KHÔNG CÓ LỜI GIẢI THÍCH NGOÀI MẢNG JSON.

            MẪU PHÂN CẢNH EXCEL NÂNG CAO:
            {{
                "type": "code",
                "content": "sheet.name = 'Vũ_Demo'\\nsheet.range('A1').value = 'Xong'\\nsheet.range('A1').color = (255, 255, 0)",
                "speech": "Giờ mình đổi tên sheet và tô màu vàng cho ô A1 để anh em dễ nhìn nhé.",
                "display_file": {{
                    "type": "excel",
                    "data": {{
                        "sheet_name": "Vũ_Demo",
                        "values": {{"A1": "Xong"}},
                        "colors": {{"A1": [255, 255, 0]}}
                    }}
                }}
            }}
            """
        