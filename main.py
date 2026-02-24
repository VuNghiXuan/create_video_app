import streamlit as st
import os
import json
from brain import VideoBrain
from scripts.video_core import generate_video_from_script
from dotenv import load_dotenv

load_dotenv()

# Cấu hình đường dẫn
INPUT_DIR = r"D:\ThanhVu\AI_code\create_video_app\inputs"
OUTPUT_DIR = r"D:\ThanhVu\AI_code\create_video_app\outputs"
ASSET_DIR = r"D:\ThanhVu\AI_code\create_video_app\assets" # Folder ảnh mới nâng cấp
os.makedirs(INPUT_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(ASSET_DIR, exist_ok=True)

st.set_page_config(page_title="Vũ AI Video Creator", page_icon="🎬", layout="wide")

# --- CUSTOM CSS CHO ĐẸP ---
st.markdown("""
    <style>
    .stButton>button { width: 100%; border-radius: 5px; height: 3em; background-color: #007bff; color: white; }
    .stExpander { border: 1px solid #6c757d; border-radius: 10px; }
    </style>
    """, unsafe_allow_html=True)

st.title("🎬 AI Video Course Generator - Pro Version")

# --- SIDEBAR: CẤU HÌNH & ASSETS ---
with st.sidebar:
    st.header("⚙️ Hệ thống")
    provider = st.selectbox("Bộ não AI", ["Gemini", "Groq", "Ollama"])
    teacher_gender = st.selectbox("Giảng viên", ["Nữ (Hoài My)", "Nam (Nam Minh)"])
    st.session_state['gender'] = "female" if "Nữ" in teacher_gender else "male"
    
    st.divider()
    st.header("🖼️ Thư viện Assets")
    assets = os.listdir(ASSET_DIR)
    if assets:
        for a in assets: st.caption(f"🖼️ {a}")
    else:
        st.warning("Chưa có ảnh trong /assets")

# --- MAIN LAYOUT ---
col_ctrl, col_preview = st.columns([1, 1.2], gap="large")

with col_ctrl:
    st.subheader("🎮 Điều khiển sản xuất")
    
    # --- BƯỚC 1: KỊCH BẢN ---
    with st.expander("📝 BƯỚC 1: KHỞI TẠO NỘI DUNG", expanded=True):
        mode = st.radio("Nguồn kịch bản:", ["Tạo mới", "Chỉnh sửa file cũ"])
        
        if mode == "Tạo mới":
            topic = st.text_area("Chủ đề video:", placeholder="Ví dụ: Cách dùng hàm IF trong Excel...")
            new_fn = st.text_input("Tên file lưu:", "script_moi")
            if st.button("🧠 AI SOẠN KỊCH BẢN"):
                if topic:
                    with st.spinner("AI đang viết kịch bản vạn năng..."):
                        brain = VideoBrain(provider=provider)
                        data = brain.generate_script(topic)
                        path = os.path.join(INPUT_DIR, f"{new_fn}.json")
                        with open(path, 'w', encoding='utf-8') as f:
                            json.dump(data, f, ensure_ascii=False, indent=2)
                        st.session_state['editing_path'] = path
                        st.success("Đã soạn xong! Qua tab bên phải để sửa nếu cần.")
                else:
                    st.warning("Nhập chủ đề đã Vũ ơi!")
        else:
            files = [f for f in os.listdir(INPUT_DIR) if f.endswith('.json')]
            if files:
                target = st.selectbox("Chọn file kịch bản:", files)
                if st.button("📝 Mở để chỉnh sửa"):
                    st.session_state['editing_path'] = os.path.join(INPUT_DIR, target)

    # --- BƯỚC 2: RENDER ---
    st.write("---")
    with st.expander("🚀 BƯỚC 2: XUẤT BẢN VIDEO", expanded=True):
        current_s = st.session_state.get('editing_path')
        if current_s:
            st.info(f"Đang chọn: {os.path.basename(current_s)}")
            if st.button("🎬 BẮT ĐẦU RENDER VIDEO", type="primary"):
                out_name = os.path.basename(current_s).replace(".json", ".mp4")
                out_path = os.path.join(OUTPUT_DIR, out_name)
                with st.status("Sản xuất video...", expanded=True) as s:
                    try:
                        generate_video_from_script(current_s, out_path)
                        s.update(label="✅ Hoàn tất!", state="complete")
                        st.session_state['last_video'] = out_path
                        st.balloons()
                    except Exception as e:
                        st.error(f"Lỗi render: {e}")
        else:
            st.caption("Hãy tạo hoặc chọn kịch bản trước.")

# --- BÊN PHẢI: PREVIEW & EDITOR ---
with col_preview:
    tab_edit, tab_view = st.tabs(["📝 Chỉnh sửa kịch bản", "📺 Xem Video"])
    
    with tab_edit:
        edit_p = st.session_state.get('editing_path')
        if edit_p and os.path.exists(edit_p):
            with open(edit_p, 'r', encoding='utf-8') as f:
                raw_json = f.read()
            
            # CHO PHÉP SỬA TRỰC TIẾP TRÊN GIAO DIỆN
            new_json_str = st.text_area("Nội dung JSON (Có thể sửa trực tiếp):", value=raw_json, height=450)
            
            if st.button("💾 Lưu thay đổi kịch bản"):
                try:
                    updated_data = json.loads(new_json_str)
                    with open(edit_p, 'w', encoding='utf-8') as f:
                        json.dump(updated_data, f, ensure_ascii=False, indent=2)
                    st.success("Đã lưu kịch bản mới!")
                except:
                    st.error("JSON sai định dạng rồi Vũ ơi, kiểm tra lại dấu ngoặc nhé.")
        else:
            st.info("Kịch bản sẽ hiện ở đây để bạn chỉnh sửa.")

    with tab_view:
        v_file = st.session_state.get('last_video')
        if v_file and os.path.exists(v_file):
            st.video(v_file)
            with open(v_file, "rb") as f:
                st.download_button("📥 Tải video về máy", f, file_name=os.path.basename(v_file))
        else:
            st.info("Chưa có video nào được render.")