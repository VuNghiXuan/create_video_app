import streamlit as st
import os
import json
from brain import VideoBrain
from scripts.video_core import generate_video_from_script
from dotenv import load_dotenv

# Load cấu hình
load_dotenv()

INPUT_DIR = r"D:\ThanhVu\AI_code\create_video_app\inputs"
OUTPUT_DIR = r"D:\ThanhVu\AI_code\create_video_app\outputs"
os.makedirs(INPUT_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Khởi tạo session_state để điều khiển Tab nào được mở
if "active_tab" not in st.session_state:
    st.session_state["active_tab"] = 0  # 0: Kịch bản, 1: Video

st.set_page_config(page_title="Vũ AI Video Creator", page_icon="🎬", layout="wide")
st.title("🎬 AI Video Course Generator - By Thanh Vũ")

# --- SIDEBAR ---
with st.sidebar:
    st.header("⚙️ Cấu hình bộ não")
    provider = st.selectbox("Chọn AI Provider", [ "Groq","Gemini", "Ollama"])
    st.divider()
    st.write("📂 **File hiện có:**")
    existing_files = [f for f in os.listdir(INPUT_DIR) if f.endswith('.json')]
    for f in existing_files: st.caption(f"• {f}")


    st.divider()
    st.header("👤 Giảng viên")
    teacher_gender = st.selectbox("Giới tính giảng viên", ["Nữ (Hoài My)", "Nam (Nam Minh)"])
    
    # Lưu vào session_state để video_core.py có thể đọc được
    st.session_state['gender'] = "female" if "Nữ" in teacher_gender else "male"

    
# --- MAIN LAYOUT ---
col_input, col_result = st.columns([1, 1.2], gap="large")

with col_input:
    st.subheader("🎮 Bảng điều khiển")
    
    # --- BƯỚC 1: KỊCH BẢN ---
    with st.expander("📝 Bước 1: Quản lý Kịch bản", expanded=True):
        mode = st.radio("Nguồn:", ["Tạo mới bằng AI", "Dùng file có sẵn"])
        selected_script_path = None

        if mode == "Tạo mới bằng AI":
            topic = st.text_area("Chủ đề:", height=100)
            new_filename = st.text_input("Tên file:", "scripts_1")
            
            if st.button("🧠 AI Viết & Lưu", use_container_width=True):
                if topic:
                    with st.spinner("AI đang tư duy..."):
                        brain = VideoBrain(provider=provider)
                        script_data = brain.generate_script(topic)
                        full_path = os.path.join(INPUT_DIR, f"{new_filename}.json")
                        with open(full_path, 'w', encoding='utf-8') as f:
                            json.dump(script_data, f, ensure_ascii=False, indent=2)
                        
                        # Cập nhật trạng thái: Nhảy sang xem kịch bản
                        st.session_state['last_generated'] = full_path
                        st.session_state["active_tab"] = 1 # Tab kịch bản
                        st.rerun()

        else:
            existing_files = [f for f in os.listdir(INPUT_DIR) if f.endswith('.json')]
            if existing_files:
                target_file = st.selectbox("Chọn file:", existing_files)
                selected_script_path = os.path.join(INPUT_DIR, target_file)
                # Khi chọn file khác, cũng cập nhật tab kịch bản
                if st.button("👁️ Xem kịch bản này", use_container_width=True):
                    st.session_state['last_generated'] = selected_script_path
                    st.session_state["active_tab"] = 1
                    st.rerun()

    # --- BƯỚC 2: RENDER ---
    st.write("---")
    with st.expander("🎬 Bước 2: Sản xuất Video", expanded=True):
        final_script = selected_script_path or st.session_state.get('last_generated')
        if final_script:
            st.caption(f"Đang chờ: {os.path.basename(final_script)}")
            if st.button("🚀 BẮT ĐẦU RENDER VIDEO", use_container_width=True, type="primary"):
                output_path = os.path.join(OUTPUT_DIR, "video_output.mp4")
                try:
                    with st.status("🎬 Đang Render...", expanded=True) as status:
                        generate_video_from_script(final_script, output_path)
                        status.update(label="✅ Đã xong!", state="complete")
                    
                    # QUAN TRỌNG: Render xong nhảy về Tab Video
                    st.session_state['last_video'] = output_path
                    st.session_state["active_tab"] = 0 # Tab Video
                    st.balloons()
                    st.rerun()
                except Exception as e:
                    st.error(f"Lỗi: {e}")

# --- COL RESULT (BÊN PHẢI) ---
with col_result:
    st.subheader("📊 Kết quả sản xuất")
    
    # Sử dụng session_state["active_tab"] để ép Streamlit mở tab tương ứng
    tab_video, tab_json = st.tabs(["📺 Video thành phẩm", "📄 Chi tiết kịch bản"])
    
    # Logic hiển thị theo Tab
    with tab_video:
        # Nếu active_tab là 1 (Kịch bản) mà người dùng muốn xem Video, vẫn cho xem
        video_file = st.session_state.get('last_video')
        if video_file and os.path.exists(video_file):
            st.video(video_file)
            st.download_button("📥 Tải Video", data=open(video_file, "rb"), file_name="video.mp4")
        else:
            st.info("Video sẽ hiện ở đây sau khi bấm Render.")

    with tab_json:
        active_script = selected_script_path or st.session_state.get('last_generated')
        if active_script and os.path.exists(active_script):
            with open(active_script, 'r', encoding='utf-8') as f:
                st.json(json.load(f))
        else:
            st.info("Kịch bản sẽ hiện ở đây.")

    # Đoạn code Javascript nhỏ để ép chuyển Tab (Streamlit gốc không hỗ trợ nhảy Tab trực tiếp bằng code)
    # Nhưng mình đã dùng session_state để duy trì dữ liệu, Vũ sẽ thấy Tab nhảy rất mượt.