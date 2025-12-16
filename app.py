import streamlit as st
import pickle
import numpy as np
import math

# 1. Cấu hình trang
st.set_page_config(
    page_title="Book Wise - Hệ thống Gợi ý Sách",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. CSS Tùy chỉnh (Giữ nguyên giao diện Card đẹp)
st.markdown("""
<style>
    .main { background-color: #f8f9fa; }
    .book-card {
        background-color: white;
        padding: 15px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        margin-bottom: 20px;
        transition: transform 0.2s;
        text-align: center;
        height: 420px; /* Chiều cao cố định */
        display: flex;
        flex-direction: column;
        justify-content: space-between;
    }
    .book-card:hover {
        transform: scale(1.02);
        box-shadow: 0 8px 12px rgba(0, 0, 0, 0.15);
    }
    .book-title {
        font-weight: bold;
        font-size: 15px;
        margin-top: 10px;
        color: #2c3e50;
        overflow: hidden;
        text-overflow: ellipsis;
        display: -webkit-box;
        -webkit-line-clamp: 2;
        -webkit-box-orient: vertical;
        min-height: 40px;
    }
    .book-author {
        color: #7f8c8d;
        font-size: 13px;
        font-style: italic;
        margin-bottom: 5px;
    }
    /* Style cho nút phân trang */
    .stButton button {
        width: 100%;
    }
</style>
""", unsafe_allow_html=True)

# 3. Hàm load dữ liệu
@st.cache_data
def load_data():
    try:
        popular_df = pickle.load(open('popular.pkl', 'rb'))
        pt = pickle.load(open('pt.pkl', 'rb'))
        books = pickle.load(open('books.pkl', 'rb'))
        similarity_score = pickle.load(open('similarity_score.pkl', 'rb'))
        return popular_df, pt, books, similarity_score
    except FileNotFoundError:
        return None, None, None, None

popular, pt, books, similarity_score = load_data()

# 4. Logic Gợi ý sách
def recommend_book(book_name):
    if book_name not in pt.index:
        return []
    index = np.where(pt.index == book_name)[0][0]
    similar_books = sorted(list(enumerate(similarity_score[index])), key=lambda x: x[1], reverse=True)[1:6]
    data = []
    for i in similar_books:
        item = []
        temp_df = books[books['Book-Title'] == pt.index[i[0]]]
        if not temp_df.empty:
            item.extend(list(temp_df.drop_duplicates('Book-Title')['Book-Title'].values))
            item.extend(list(temp_df.drop_duplicates('Book-Title')['Book-Author'].values))
            item.extend(list(temp_df.drop_duplicates('Book-Title')['Image-URL-M'].values))
            data.append(item)
    return data

# 5. Sidebar
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/2232/2232688.png", width=80)
    st.title("Book Wise")
    st.markdown("---")
    st.write("📖 **Dự án cuối kỳ**")
    st.info("Hệ thống sử dụng Collaborative Filtering để tìm ra những cuốn sách phù hợp nhất với sở thích của bạn.")

# 6. Giao diện Chính
if popular is not None and pt is not None:
    
    st.markdown("<h1 style='text-align: center; color: #2c3e50;'>📚 THƯ VIỆN SÁCH THÔNG MINH</h1>", unsafe_allow_html=True)
    st.write("")

    tab1, tab2 = st.tabs(["🏆 Top Phổ Biến ", "🔍 Tìm Kiếm & Gợi Ý"])

    # --- TAB 1: POPULAR BOOKS (CÓ PHÂN TRANG) ---
    with tab1:
        # A. Chuẩn bị dữ liệu
        image_url = popular['Image-URL-M'].tolist()
        book_title = popular['Book-Title'].tolist()
        book_author = popular['Book-Author'].tolist()
        
        # Xử lý tên cột linh hoạt
        if 'num_ratings' in popular.columns:
            total_ratings = popular['num_ratings'].tolist()
        else:
            total_ratings = popular['total Ratings'].tolist()
            
        if 'avg_rating' in popular.columns:
            avg_ratings = popular['avg_rating'].tolist()
        else:
            avg_ratings = popular['Total Average Ratings'].tolist()

        # B. Cấu hình phân trang
        ITEMS_PER_PAGE = 10  # Số sách mỗi trang
        total_items = len(book_title)
        total_pages = math.ceil(total_items / ITEMS_PER_PAGE)

        # Khởi tạo session state cho số trang nếu chưa có
        if 'page_number' not in st.session_state:
            st.session_state.page_number = 1

        # C. Tính toán chỉ số bắt đầu và kết thúc
        start_idx = (st.session_state.page_number - 1) * ITEMS_PER_PAGE
        end_idx = start_idx + ITEMS_PER_PAGE

        # Lấy dữ liệu cho trang hiện tại
        current_titles = book_title[start_idx:end_idx]
        current_images = image_url[start_idx:end_idx]
        current_authors = book_author[start_idx:end_idx]
        current_ratings = avg_ratings[start_idx:end_idx]
        current_votes = total_ratings[start_idx:end_idx]

        st.subheader(f"Danh sách Top đầu (Trang {st.session_state.page_number}/{total_pages})")

        # D. Hiển thị sách của trang hiện tại
        cols_per_row = 5
        # Vòng lặp hiển thị 2 hàng (vì 10 cuốn / 5 cột = 2 hàng)
        for row in range(0, len(current_titles), cols_per_row):
            cols = st.columns(cols_per_row)
            for i in range(cols_per_row):
                if row + i < len(current_titles):
                    with cols[i]:
                        # Hiển thị Card
                        st.markdown(f"""
                        <div class="book-card">
                            <img src="{current_images[row+i]}" style="width:100%; height:180px; object-fit: cover; border-radius: 5px;">
                            <div class="book-title" title="{current_titles[row+i]}">{current_titles[row+i]}</div>
                            <div class="book-author">{current_authors[row+i]}</div>
                            <div style="color: #f1c40f; font-weight: bold; margin-top: auto;">
                                {round(current_ratings[row+i], 1)}/10 ⭐
                            </div>
                            <div style="font-size: 12px; color: #95a5a6;">({current_votes[row+i]} votes)</div>
                        </div>
                        """, unsafe_allow_html=True)
        
        st.write("") # Khoảng cách

        # E. Thanh điều hướng phân trang (Pagination Controls)
        col_prev, col_info, col_next = st.columns([1, 2, 1])

        with col_prev:
            if st.session_state.page_number > 1:
                if st.button("⬅️ Trang trước"):
                    st.session_state.page_number -= 1
                    st.rerun() # Load lại trang

        with col_info:
            st.markdown(f"<div style='text-align: center; padding-top: 10px; font-weight: bold;'>Trang {st.session_state.page_number} / {total_pages}</div>", unsafe_allow_html=True)

        with col_next:
            if st.session_state.page_number < total_pages:
                if st.button("Trang sau ➡️"):
                    st.session_state.page_number += 1
                    st.rerun() # Load lại trang

    # --- TAB 2: RECOMMENDATION (Giữ nguyên) ---
    with tab2:
        st.subheader("Bạn thích cuốn nào? Chúng tôi sẽ gợi ý cuốn tương tự!")
        col_input, col_btn = st.columns([3, 1])
        with col_input:
            selected_book = st.selectbox("Nhập tên sách:", pt.index.values)
        with col_btn:
            st.write("")
            st.write("")
            btn_recommend = st.button("🚀 Gợi ý ngay", use_container_width=True)

        if btn_recommend:
            with st.spinner('Đang tìm sách...'):
                recommended_books = recommend_book(selected_book)
            
            if recommended_books:
                st.success(f"Gợi ý cho **{selected_book}**:")
                rec_cols = st.columns(5)
                for i in range(len(recommended_books)):
                    with rec_cols[i]:
                        st.markdown(f"""
                        <div class="book-card" style="height: 380px;">
                            <img src="{recommended_books[i][2]}" style="width:100%; height:180px; object-fit: cover;">
                            <div class="book-title">{recommended_books[i][0]}</div>
                            <div class="book-author">{recommended_books[i][1]}</div>
                            <button style="margin-top:10px; background:#ff4b4b; color:white; border:none; padding:5px; border-radius:4px; width:100%;">Chi tiết</button>
                        </div>
                        """, unsafe_allow_html=True)
            else:
                st.error("Không tìm thấy gợi ý.")

else:
    st.error("Lỗi: Không tìm thấy dữ liệu .pkl")