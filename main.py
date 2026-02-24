import streamlit as st
import os
import json
from brain import VideoBrain
from scripts.video_core import generate_video_from_script
from dotenv import load_dotenv

# --- 0. CẤU HÌNH ĐƯỜNG DẪN TỰ ĐỘNG ---
load_dotenv()
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INPUT_DIR = os.path.join(BASE_DIR, "inputs")
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")
ASSET_DIR = os.path.join(BASE_DIR, "assets")

# Tạo thư mục nếu chưa có
for d in [INPUT_DIR, OUTPUT_DIR, ASSET_DIR]:
    os.makedirs(d, exist_ok=True)

st.set_page_config(page_title="Vũ AI Video Creator", page_icon="🎬", layout="wide")

# --- 1. CUSTOM CSS (ĐÃ FIX LỖI TÀNG HÌNH) ---
st.markdown("""
    <style>
    /* Chỉ bo góc và đổi màu nút, không can thiệp màu chữ nhập liệu */
    .stButton>button { width: 100%; border-radius: 5px; height: 3em; background-color: #007bff; color: white; font-weight: bold; }
    .stExpander { border: 1px solid #444; border-radius: 10px; }
    </style>
    """, unsafe_allow_html=True)

st.title("🎬 AI Video Course Generator - Pro Version")

# --- 2. SIDEBAR ---
with st.sidebar:
    st.header("⚙️ Cấu hình hệ thống")
    provider = st.selectbox("Bộ não AI", ["Gemini", "Groq", "Ollama"])
    teacher_gender = st.selectbox("Giảng viên", ["Nữ (Hoài My)", "Nam (Nam Minh)"])
    st.session_state['gender'] = "female" if "Nữ" in teacher_gender else "male"
    
    st.divider()
    if st.button("🔄 Làm mới danh sách file"):
        st.rerun()

    st.header("🖼️ Thư viện Assets")
    assets = [f for f in os.listdir(ASSET_DIR) if f.endswith(('.png', '.jpg', '.jpeg'))]
    if assets:
        for a in assets: st.caption(f"✅ {a}")
    else:
        st.warning("⚠️ Thiếu lecturer.png trong /assets")

# --- 3. MAIN LAYOUT ---
col_ctrl, col_preview = st.columns([1, 1.2], gap="large")

with col_ctrl:
    st.subheader("🎮 Bàn điều khiển")
    
    # --- BƯỚC 1: QUẢN LÝ KỊCH BẢN ---
    with st.expander("📝 BƯỚC 1: KỊCH BẢN (JSON)", expanded=True):
        # Lấy danh sách file mới nhất mỗi lần load
        all_json_files = sorted([f for f in os.listdir(INPUT_DIR) if f.endswith('.json')])
        
        mode = st.radio("Thao tác:", ["Chọn kịch bản có sẵn", "Tạo mới kịch bản"], key="script_mode")
        
        if mode == "Tạo mới kịch bản":
            topic = st.text_area("Chủ đề bài học:", placeholder="Ví dụ: Cách dùng hàm IF...")
            new_fn = st.text_input("Tên file lưu (không cần .json):", "script_so_1")
            
            if st.button("🧠 AI SOẠN KỊCH BẢN"):
                if topic:
                    with st.spinner("AI đang soạn bài..."):
                        try:
                            brain = VideoBrain(provider=provider)
                            data = brain.generate_script(topic)
                            file_name = f"{new_fn}.json" if not new_fn.endswith(".json") else new_fn
                            save_path = os.path.join(INPUT_DIR, file_name)
                            
                            with open(save_path, 'w', encoding='utf-8') as f:
                                json.dump(data, f, ensure_ascii=False, indent=2)
                            
                            st.session_state['editing_path'] = save_path
                            st.success(f"Đã tạo: {file_name}")
                            st.rerun() 
                        except Exception as e:
                            st.error(f"Lỗi AI: {e}")
        
        else: # Chọn kịch bản có sẵn
            if all_json_files:
                # Logic chọn file thông minh
                current_edit = st.session_state.get('editing_path', "")
                curr_fn = os.path.basename(current_edit)
                
                try:
                    def_idx = all_json_files.index(curr_fn) if curr_fn in all_json_files else 0
                except:
                    def_idx = 0

                target = st.selectbox("Chọn file từ thư mục /inputs:", all_json_files, index=def_idx)
                
                if st.button("📝 Mở file này để sửa/render"):
                    st.session_state['editing_path'] = os.path.join(INPUT_DIR, target)
                    st.rerun()
            else:
                st.info("Thư mục inputs đang trống. Hãy chọn 'Tạo mới'.")

    # --- BƯỚC 2: RENDER VIDEO ---
    st.write("")
    with st.expander("🚀 BƯỚC 2: RENDER & XUẤT BẢN", expanded=True):
        editing_p = st.session_state.get('editing_path')
        if editing_p and os.path.exists(editing_p):
            fn = os.path.basename(editing_p)
            st.warning(f"🎯 File đang sẵn sàng: {fn}")
            
            if st.button("🎬 BẮT ĐẦU RENDER VIDEO", type="primary"):
                out_name = fn.replace(".json", ".mp4")
                out_path = os.path.join(OUTPUT_DIR, out_name)
                
                with st.status("🏗️ Đang xử lý video...", expanded=True) as status:
                    try:
                        generate_video_from_script(editing_p, out_path)
                        status.update(label="✅ Render hoàn tất!", state="complete")
                        st.session_state['last_video'] = out_path
                        st.balloons()
                    except Exception as e:
                        st.error(f"Lỗi Render: {e}")
        else:
            st.caption("Vui lòng chọn hoặc tạo kịch bản ở Bước 1.")

# --- 4. PREVIEW & EDITOR (BÊN PHẢI) ---
with col_preview:
    tab_edit, tab_view = st.tabs(["🛠️ Trình sửa JSON", "📺 Xem thành phẩm"])
    
    with tab_edit:
        edit_p = st.session_state.get('editing_path')
        if edit_p and os.path.exists(edit_p):
            with open(edit_p, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Text area tự động lấy màu theo Theme (Sáng hoặc Tối)
            new_json_data = st.text_area("Nội dung kịch bản:", value=content, height=500)
            
            if st.button("💾 Lưu thay đổi"):
                try:
                    parsed = json.loads(new_json_data)
                    with open(edit_p, 'w', encoding='utf-8') as f:
                        json.dump(parsed, f, ensure_ascii=False, indent=2)
                    st.success("Đã lưu!")
                except:
                    st.error("JSON sai định dạng rồi!")
        else:
            st.info("Kịch bản sẽ hiện ra đây sau khi bạn chọn file ở Bước 1.")

    with tab_view:
        v_file = st.session_state.get('last_video')
        if v_file and os.path.exists(v_file):
            st.video(v_file)
            with open(v_file, "rb") as f:
                st.download_button("📥 Tải Video", f, file_name=os.path.basename(v_file))
        else:
            st.info("Video sẽ xuất hiện ở đây sau khi render xong.")