import streamlit as st
from streamlit_gsheets import GSheetsConnection
import pandas as pd
from datetime import datetime

# --- CẤU HÌNH TRANG ---
st.set_page_config(page_title="Hệ Thống Báo Cáo Online", layout="wide")

# --- KẾT NỐI GOOGLE SHEETS ---
conn = st.connection("gsheets", type=GSheetsConnection)

def load_data():
    # Đọc dữ liệu từ Google Sheets
    return conn.read(worksheet="jobs", ttl=0)

# --- BỘ LỌC SIDEBAR ---
st.sidebar.header("🔍 BỘ LỌC")
team_list = ["Tổ 1", "Tổ 2", "Tổ 3", "Văn phòng"]
sel_team = st.sidebar.selectbox("Đơn vị/Tổ:", team_list)

week_list = [f"Tuần {str(i).zfill(2)}" for i in range(1, 53)]
sel_week = st.sidebar.selectbox("Tuần làm việc:", week_list, index=int(datetime.now().isocalendar()[1])-1)

type_list = ["Đăng ký công việc", "Báo cáo công việc"]
sel_type = st.sidebar.selectbox("Loại hình:", type_list)

staff_list = ["Nguyễn Văn A", "Trần Thị B", "Lê Văn C"]
sel_staff = st.sidebar.selectbox("Tên cán bộ:", staff_list)

# --- GIAO DIỆN CHÍNH ---
st.title("🚀 QUẢN LÝ CÔNG VIỆC (Dữ liệu Google Sheets)")

# Tải dữ liệu hiện tại
df = load_data()

# Lọc dữ liệu cá nhân để hiển thị
df_personal = df[(df['team'] == sel_team) & 
                  (df['week'] == sel_week) & 
                  (df['type'] == sel_type) & 
                  (df['staff'] == sel_staff)]

with st.expander("➕ Thêm công việc mới", expanded=True):
    col1, col2, col3 = st.columns([1, 3, 2])
    with col1: in_stt = st.text_input("STT")
    with col2: in_content = st.text_area("Nội dung")
    with col3:
        in_leader = st.text_input("Lãnh đạo")
        in_progress = st.text_input("Tiến độ")
        in_status = st.selectbox("Trạng thái", ["🔵 Mới", "🟡 Đang làm", "🟢 Hoàn thành", "🔴 Trễ hạn"])

    if st.button("💾 Ghi vào Google Sheets"):
        if in_content:
            new_row = pd.DataFrame([{
                "team": sel_team, "type": sel_type, "week": sel_week, "staff": sel_staff,
                "stt": in_stt, "content": in_content, "leader": in_leader, 
                "progress": in_progress, "status": in_status
            }])
            # Gộp dữ liệu mới vào dữ liệu cũ
            updated_df = pd.concat([df, new_row], ignore_index=True)
            # Ghi ngược lại Sheets
            conn.update(worksheet="jobs", data=updated_df)
            st.success("Đã đồng bộ lên Google Drive!")
            st.rerun()

# Hiển thị bảng
st.subheader(f"📋 Danh sách của {sel_staff}")
st.dataframe(df_personal, use_container_width=True)

# Xuất Excel toàn đơn vị (Lấy từ toàn bộ file Sheets)
st.divider()
if st.download_button("📥 Xuất báo cáo Toàn đơn vị (Excel)", 
                      data=df[(df['week']==sel_week) & (df['type']==sel_type)].to_csv(index=False).encode('utf-8-sig'),
                      file_name=f"BC_Tong_Hop_{sel_week}.csv"):

    st.success("Đã xuất file!")
