# daily_links_dashboard.py (phiên bản lưu file CSV)
import streamlit as st
import pandas as pd
import datetime
import os
import io
from urllib.parse import urlparse

DATA_FILE = "links_data.csv"

# --- Cấu hình trang ---
st.set_page_config(page_title="📋 Giải trình công việc", page_icon="✅", layout="wide")

# --- CSS đẹp ---
st.markdown("""
<style>
    .main {background-color: #f9fafc;}
    div[data-testid="stExpander"] {
        background: #ffffff; border-radius: 12px; box-shadow: 0px 2px 8px rgba(0,0,0,0.05);
    }
    div[data-testid="stForm"] {
        background: #f8f9fb; border-radius: 12px; padding: 16px; border: 1px solid #eee;
    }
    .link-card {
        background: #fff; padding: 14px 18px; border-radius: 12px;
        box-shadow: 0px 1px 6px rgba(0,0,0,0.07); margin-bottom: 10px;
    }
    .title {font-size: 1.05rem; font-weight: 600; color: #333;}
    .note {font-size: 0.9rem; color: #555; background: #f1f3f6;
        padding: 8px 10px; border-radius: 8px;}
    .small {font-size: 0.8rem; color: #777;}
</style>
""", unsafe_allow_html=True)

# --- Hàm xử lý dữ liệu ---
def now_str():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def load_links():
    if os.path.exists(DATA_FILE):
        try:
            df = pd.read_csv(DATA_FILE)
            return df.to_dict(orient="records")
        except Exception:
            return []
    return []

def save_links(links):
    df = pd.DataFrame(links)
    df.to_csv(DATA_FILE, index=False)
    st.session_state['links'] = links

def get_links():
    if 'links' not in st.session_state:
        st.session_state['links'] = load_links()
    return st.session_state['links']

def df_from_links(links):
    return pd.DataFrame([{
        "Tiêu đề": l["title"],
        "URL": l["url"],
        "Ghi chú": l.get("note",""),
        "Thời gian thêm": l["added"]
    } for l in links])

# --- Giao diện ---
st.title("📋 **Bảng giải trình công việc hàng ngày**")
st.markdown("Lưu lại link & ghi chú công việc mỗi ngày. Dữ liệu được giữ lại trong file `links_data.csv` 💾")

with st.expander("➕ **Thêm công việc mới**", expanded=True):
    with st.form("add_link", clear_on_submit=True):
        title = st.text_input("Tiêu đề công việc")
        url = st.text_input("Đường dẫn (link minh chứng)")
        note = st.text_area("Ghi chú thêm")
        submitted = st.form_submit_button("💾 Lưu công việc")
        if submitted:
            if not url.strip():
                st.error("⚠️ Vui lòng nhập link.")
            else:
                new_link = {
                    "title": title.strip() or url,
                    "url": url.strip(),
                    "note": note.strip(),
                    "added": now_str()
                }
                links = get_links()
                links.insert(0, new_link)
                save_links(links)
                st.success("✅ Đã thêm công việc!")
                st.rerun()

st.markdown("---")

# --- Danh sách công việc ---
search = st.text_input("🔍 Tìm công việc", placeholder="Nhập tiêu đề hoặc link...")
links = get_links()

if search.strip():
    q = search.lower()
    filtered = [l for l in links if q in l["title"].lower() or q in l["url"].lower()]
else:
    filtered = links

st.subheader(f"📌 Danh sách công việc ({len(filtered)})")

if not filtered:
    st.info("Chưa có công việc nào. Thêm ở trên nhé 👆")
else:
    for idx, link in enumerate(filtered):
        with st.container():
            st.markdown(f"""
            <div class='link-card'>
                <div class='title'>🔗 {link['title']}</div>
                <div class='small'>{urlparse(link['url']).netloc} — {link['added']}</div>
                <a href="{link['url']}" target="_blank">
                    <button style="background:#2b8cff;color:white;padding:6px 14px;border:none;border-radius:8px;margin-top:6px">Mở link</button>
                </a>
            """, unsafe_allow_html=True)

            if link.get('note'):
                st.markdown(f"<div class='note'>{link['note']}</div>", unsafe_allow_html=True)

            cols = st.columns([1,1,5])
            if cols[0].button("🗑️ Xóa", key=f"del_{idx}"):
                links.remove(link)
                save_links(links)
                st.rerun()
            if cols[1].button("✏️ Sửa", key=f"edit_{idx}"):
                with st.form(f"edit_form_{idx}", clear_on_submit=True):
                    new_t = st.text_input("Tiêu đề", value=link["title"])
                    new_u = st.text_input("Link", value=link["url"])
                    new_n = st.text_area("Ghi chú", value=link.get("note", ""))
                    ok = st.form_submit_button("Lưu thay đổi")
                    if ok:
                        link.update({"title": new_t, "url": new_u, "note": new_n})
                        save_links(links)
                        st.success("✅ Đã cập nhật!")
                        st.rerun()
            st.markdown("</div>", unsafe_allow_html=True)

# --- Xuất dữ liệu ---
st.markdown("---")
st.subheader("📤 Xuất báo cáo")

if links:
    df = df_from_links(links)
    csv = df.to_csv(index=False).encode('utf-8')
    st.download_button("📥 Tải file CSV", data=csv,
                       file_name=f"bao_cao_{datetime.date.today()}.csv",
                       mime="text/csv")
    st.dataframe(df, use_container_width=True)
else:
    st.caption("Chưa có dữ liệu để xuất.")
