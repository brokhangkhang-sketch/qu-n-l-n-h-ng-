import streamlit as st
import hashlib
from datetime import datetime
import pandas as pd

# ═══════════════════════════════════════════════════════════════════════════════
#  CẤU HÌNH TRANG WEB & BẢNG MÀU GỐC
# ═══════════════════════════════════════════════════════════════════════════════
st.set_page_config(page_title="OrderPro v2 - Hệ thống Quản lý Đơn hàng", layout="wide", page_icon="📋")

# Cấu hình phong cách giao diện tối (Dark Mode tương đương giao diện Tkinter gốc)
st.markdown("""
    <style>
    .main { background-color: #0f172a; color: #f1f5f9; }
    div[data-testid="stSidebar"] { background-color: #1e293b; }
    .stButton>button { width: 100%; background-color: #6366f1; color: white; border-radius: 6px; }
    .stButton>button:hover { background-color: #8b5cf6; color: white; }
    h1, h2, h3 { color: #f1f5f9 !important; }
    </style>
""", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════════════
#  DỮ LIỆU GỐC & LOGIC XỬ LÝ ĐƯỢC GIỮ NGUYÊN TUYỆT ĐỐI
# ═══════════════════════════════════════════════════════════════════════════════
def _hash(pw): 
    return hashlib.sha256(pw.encode()).hexdigest()

# Khởi tạo Session State để lưu trữ dữ liệu động giống như bộ nhớ ứng dụng Tkinter
if "USERS" not in st.session_state:
    st.session_state.USERS = [
        {"id": 1, "username": "admin",    "password": _hash("admin123"),  "fullname": "Nguyễn Quản Trị",   "email": "admin@orderpro.vn",  "role": "admin",  "active": True,  "created": "01/01/2026"},
        {"id": 2, "username": "nhanvien", "password": _hash("nv123"),      "fullname": "Trần Thị Nhân Viên", "email": "nv@orderpro.vn",     "role": "staff",  "active": True,  "created": "15/02/2026"},
        {"id": 3, "username": "viewer",   "password": _hash("view123"),    "fullname": "Lê Xem Thôi",        "email": "view@orderpro.vn",   "role": "viewer", "active": False, "created": "10/03/2026"},
    ]

if "ORDERS" not in st.session_state:
    st.session_state.ORDERS = [
        {"id": "#ĐH-00142", "customer": "Nguyễn Văn An",   "product": "Laptop Dell XPS 15",         "date": "31/05/2026", "total": 32500000, "status": "Đang giao",    "payment": "MoMo",       "city": "TP.HCM"},
        {"id": "#ĐH-00141", "customer": "Trần Thị Bình",   "product": "iPhone 16 Pro Max",           "date": "30/05/2026", "total": 28900000, "status": "Hoàn thành",   "payment": "VNPAY",      "city": "Hà Nội"},
        {"id": "#ĐH-00140", "customer": "Lê Minh Cường",   "product": 'Màn hình LG 27" 4K',          "date": "30/05/2026", "total":  8200000, "status": "Chờ xác nhận", "payment": "ZaloPay",    "city": "Đà Nẵng"},
        {"id": "#ĐH-00139", "customer": "Phạm Thu Hương",  "product": "AirPods Pro 2nd Gen",         "date": "29/05/2026", "total":  5490000, "status": "Đã huỷ",       "payment": "COD",        "city": "Cần Thơ"},
        {"id": "#ĐH-00138", "customer": "Hoàng Quốc Dũng", "product": "Samsung Galaxy Tab S9",       "date": "29/05/2026", "total": 18700000, "status": "Hoàn thành",   "payment": "Visa",       "city": "TP.HCM"},
        {"id": "#ĐH-00137", "customer": "Vũ Thị Lan",      "product": "Bàn phím Keychron K8",        "date": "28/05/2026", "total":  2150000, "status": "Đang giao",    "payment": "MasterCard", "city": "Hà Nội"},
        {"id": "#ĐH-00136", "customer": "Đỗ Văn Khoa",     "product": "Chuột Logitech MX Master 3",  "date": "28/05/2026", "total":  1890000, "status": "Chờ xác nhận", "payment": "MoMo",       "city": "Hải Phòng"},
        {"id": "#ĐH-00135", "customer": "Bùi Thị Mai",     "product": "Tai nghe Sony WH-1000XM5",    "date": "27/05/2026", "total":  7800000, "status": "Hoàn thành",   "payment": "PayPal",     "city": "TP.HCM"},
        {"id": "#ĐH-00134", "customer": "Ngô Văn Tùng",    "product": "Webcam Logitech C920",        "date": "27/05/2026", "total":  1350000, "status": "Đang giao",    "payment": "VNPAY",      "city": "Đà Nẵng"},
        {"id": "#ĐH-00133", "customer": "Đinh Thị Nga",    "product": "Ổ cứng SSD Samsung 1TB",      "date": "26/05/2026", "total":  2490000, "status": "Hoàn thành",   "payment": "ZaloPay",    "city": "Hà Nội"},
    ]

if "next_id" not in st.session_state: st.session_state.next_id = 143
if "next_uid" not in st.session_state: st.session_state.next_uid = 4

MAP_CHECKPOINTS = {
    "Chờ xác nhận": [{"name": "Kho Hà Nội", "done": True}, {"name": "Trung tâm phân loại", "done": False}, {"name": "Giao hàng", "done": False}],
    "Đang giao": [{"name": "Kho xuất phát", "done": True}, {"name": "Trạm trung chuyển", "done": True}, {"name": "Shipper đang giao", "done": False}],
    "Hoàn thành": [{"name": "Kho xuất phát", "done": True}, {"name": "Trạm trung chuyển", "done": True}, {"name": "Đã giao thành công", "done": True}],
    "Đã huỷ": [{"name": "Đơn bị huỷ", "done": False}],
}

STATUS_COLORS = {
    "Hoàn thành":   {"icon": "✅", "color": "green"},
    "Đang giao":    {"icon": "🚚", "color": "blue"},
    "Chờ xác nhận": {"icon": "⏳", "color": "orange"},
    "Đã huỷ":       {"icon": "❌", "color": "red"},
}

PAYMENT_METHODS = {
    "MoMo": {"icon": "💜", "desc": "Ví MoMo"}, "VNPAY": {"icon": "🔵", "desc": "VNPAY QR"},
    "ZaloPay": {"icon": "🔷", "desc": "Ví ZaloPay"}, "ViettelPay": {"icon":"🔴", "desc": "Viettel Money"},
    "COD": {"icon": "💵", "desc": "Tiền mặt (COD)"}, "Visa": {"icon": "💳", "desc": "Thẻ Visa"},
    "MasterCard": {"icon":"💳", "desc": "MasterCard"}, "PayPal": {"icon": "🅿️", "desc": "PayPal"},
    "Stripe": {"icon": "⚡", "desc": "Stripe"},
}

ROLE_LABELS = {"admin": "Quản trị viên", "staff": "Nhân viên", "viewer": "Chỉ xem"}

# ═══════════════════════════════════════════════════════════════════════════════
#  HỆ THỐNG XÁC THỰC ĐĂNG NHẬP (LOGIN GATEWAY)
# ═══════════════════════════════════════════════════════════════════════════════
if "current_user" not in st.session_state:
    st.session_state.current_user = None

if st.session_state.current_user is None:
    st.title("OrderPro v2 – Đăng nhập Hệ thống")
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("Chào mừng trở lại 👋")
        u = st.text_input("TÊN ĐĂNG NHẬP")
        p = st.text_input("MẬT KHẨU", type="password")
        if st.button("Đăng nhập System"):
            user = next((x for x in st.session_state.USERS if x["username"] == u and x["password"] == _hash(p)), None)
            if user:
                if not user["active"]:
                    st.error("⚠ Tài khoản này hiện đang bị khoá!")
                else:
                    st.session_state.current_user = user
                    st.success("Đăng nhập thành công!")
                    st.rerun()
            else:
                st.error("⚠ Sai tên đăng nhập hoặc mật khẩu!")
                
    with col2:
        st.info("**TÀI KHOẢN DEMO HỆ THỐNG:**\n"
                "- `admin` / `admin123` (Quản trị viên)\n"
                "- `nhanvien` / `nv123` (Nhân viên)\n"
                "- `viewer` / `view123` (Chỉ xem)")
else:
    # Người dùng đã đăng nhập thành công -> Điều hướng Menu Sidebar
    user = st.session_state.current_user
    st.sidebar.title(f"📋 OrderPro v2")
    st.sidebar.subheader(f"Xin chào, {user['fullname']}")
    st.sidebar.caption(f"Quyền hạn: {ROLE_LABELS[user['role']]}")
    
    menu_items = ["📦 Đơn hàng", "🗺️ Bản đồ vận chuyển", "💳 Thanh toán", "📊 Báo cáo", "⚙️ Hồ sơ"]
    if user["role"] == "admin":
        menu_items.insert(3, "👥 Tài khoản")
        
    choice = st.sidebar.radio("CHỨC NĂNG HỆ THỐNG", menu_items)
    
    if st.sidebar.button("🚪 Đăng xuất"):
        st.session_state.current_user = None
        st.rerun()

    # ═══════════════════════════════════════════════════════════════════════════
    #  PAGE 1: QUẢN LÝ ĐƠN HÀNG
    # ═══════════════════════════════════════════════════════════════════════════
    if choice == "📦 Đơn hàng":
        st.header("📦 Quản lý Đơn hàng")
        
        # Dashboard Thống kê nhanh (KPI Cards)
        total_orders = len(st.session_state.ORDERS)
        total_rev = sum(o["total"] for o in st.session_state.ORDERS)
        shipping_count = sum(1 for o in st.session_state.ORDERS if o["status"] == "Đang giao")
        done_count = sum(1 for o in st.session_state.ORDERS if o["status"] == "Hoàn thành")
        
        kpi1, kpi2, kpi3, kpi4 = st.columns(4)
        kpi1.metric("Tổng đơn hàng", total_orders)
        kpi2.metric("Tổng doanh thu", f"{total_rev:,}đ".replace(",", "."))
        kpi3.metric("Đang vận chuyển", shipping_count)
        kpi4.metric("Đã hoàn thành", done_count)
        
        st.divider()
        
        # Khối chức năng Thêm Đơn hàng (Chỉ dành cho Admin và Staff)
        if user["role"] in ["admin", "staff"]:
            with st.expander("➕ Tạo đơn hàng mới"):
                with st.form("create_order_form", clear_on_submit=True):
                    c_name = st.text_input("Tên khách hàng")
                    p_name = st.text_input("Sản phẩm")
                    o_total = st.number_input("Tổng tiền (đ)", min_value=0, step=1000)
                    o_city = st.text_input("Thành phố", value="TP.HCM")
                    o_pay = st.selectbox("Phương thức thanh toán", list(PAYMENT_METHODS.keys()))
                    
                    if st.form_submit_button("🚀 Khởi tạo đơn"):
                        if c_name and p_name:
                            new_id = f"#ĐH-00{st.session_state.next_id}"
                            st.session_state.next_id += 1
                            new_item = {
                                "id": new_id, "customer": c_name, "product": p_name,
                                "date": datetime.today().strftime("%d/%m/%Y"),
                                "total": int(o_total), "status": "Chờ xác nhận",
                                "payment": o_pay, "city": o_city
                            }
                            st.session_state.ORDERS.insert(0, new_item)
                            st.success(f"Đã tạo thành công đơn hàng {new_id}!")
                            st.rerun()
                        else:
                            st.error("Vui lòng nhập đầy đủ Tên khách và Sản phẩm!")

        # Bộ lọc và tìm kiếm dữ liệu trực quan
        f_col1, f_col2 = st.columns([1, 2])
        with f_col1:
            status_filter = st.selectbox("Lọc theo trạng thái", ["Tất cả"] + list(STATUS_COLORS.keys()))
        with f_col2:
            search_query = st.text_input("🔍 Tìm kiếm thông tin đơn hàng...", "").strip().lower()

        # Xử lý lọc dữ liệu
        filtered_orders = st.session_state.ORDERS
        if status_filter != "Tất cả":
            filtered_orders = [o for o in filtered_orders if o["status"] == status_filter]
        if search_query:
            filtered_orders = [o for o in filtered_orders if search_query in o["customer"].lower() or search_query in o["product"].lower() or search_query in o["id"].lower()]

        # Hiển thị bảng dữ liệu Dataframe chuyên nghiệp
        df_display = pd.DataFrame(filtered_orders)
        if not df_display.empty:
            st.dataframe(df_display[["id", "customer", "product", "date", "total", "payment", "status"]], use_container_width=True)
            
            # Tính năng cập nhật trạng thái đơn hàng nhanh qua Form chọn
            if user["role"] in ["admin", "staff"]:
                st.subheader("🔄 Cập nhật / Xử lý trạng thái Đơn")
                edit_col1, edit_col2 = st.columns(2)
                with edit_col1:
                    selected_order_id = st.selectbox("Chọn mã đơn hàng cần cập nhật", [o["id"] for o in filtered_orders])
                with edit_col2:
                    new_status = st.selectbox("Trạng thái mới", list(STATUS_COLORS.keys()))
                    
                if st.button("💾 Lưu thay đổi trạng thái"):
                    for o in st.session_state.ORDERS:
                        if o["id"] == selected_order_id:
                            o["status"] = new_status
                            st.success(f"Đơn hàng {selected_order_id} đã chuyển sang: {new_status}")
                            st.rerun()
        else:
            st.warning("Không có đơn hàng nào khớp với điều kiện lọc.")

    # ═══════════════════════════════════════════════════════════════════════════
    #  PAGE 2: BẢN ĐỒ VẬN CHUYỂN
    # ═══════════════════════════════════════════════════════════════════════════
    elif choice == "🗺️ Bản đồ vận chuyển":
        st.header("🗺️ Bản đồ Giám sát Vận chuyển")
        selected_order_id = st.selectbox("Chọn đơn hàng để theo dõi hành trình", [o["id"] for o in st.session_state.ORDERS])
        order_info = next((o for o in st.session_state.ORDERS if o["id"] == selected_order_id), None)
        
        if order_info:
            st.write(f"**Khách hàng:** {order_info['customer']} | **Khu vực vận chuyển:** {order_info['city']}")
            st.write(f"**Trạng thái hiện tại:** {STATUS_COLORS[order_info['status']]['icon']} {order_info['status']}")
            
            checkpoints = MAP_CHECKPOINTS.get(order_info["status"], MAP_CHECKPOINTS["Chờ xác nhận"])
            
            # Vẽ quy trình Checkpoint vận chuyển trực quan
            cols = st.columns(len(checkpoints))
            for idx, cp in enumerate(checkpoints):
                with cols[idx]:
                    if cp["done"]:
                        st.success(f"✓ {cp['name']}")
                        st.caption("🟢 Đã xử lý")
                    else:
                        st.info(f"{idx+1}. {cp['name']}")
                        st.caption("⏳ Đang chờ / Chưa tới")

    # ═══════════════════════════════════════════════════════════════════════════
    #  PAGE 3: CỔNG THANH TOÁN
    # ═══════════════════════════════════════════════════════════════════════════
    elif choice == "💳 Thanh toán":
        st.header("💳 Cổng Thanh Toán Tài Chính")
        
        gate_stats = {k: 0 for k in PAYMENT_METHODS.keys()}
        for o in st.session_state.ORDERS:
            pay = o.get("payment", "COD")
            if pay in gate_stats: gate_stats[pay] += o["total"]
            
        chart_df = pd.DataFrame(list(gate_stats.items()), columns=["Cổng Thanh Toán", "Doanh thu (VND)"])
        
        col1, col2 = st.columns([1, 1])
        with col1:
            st.subheader("Cấu hình API Kết Nối")
            for k, v in PAYMENT_METHODS.items():
                status_txt = "🟢 Connected (Live)" if k != "Stripe" else "🟡 Sandbox / Maintain"
                st.write(f"{v['icon']} **{k}** - {v['desc']} : {status_txt}")
        with col2:
            st.subheader("Biểu đồ doanh số theo cổng")
            st.bar_chart(chart_df.set_index("Cổng Thanh Toán"))

    # ═══════════════════════════════════════════════════════════════════════════
    #  PAGE 4: QUẢN LÝ TÀI KHOẢN (ĐẶC QUYỀN ADMIN GIỮ NGUYÊN)
    # ═══════════════════════════════════════════════════════════════════════════
    elif choice == "👥 Tài khoản" and user["role"] == "admin":
        st.header("👥 Quản lý Tài khoản Nhân viên")
        
        # Form thêm nhân sự mới
        with st.expander("📝 Đăng ký thành viên mới"):
            with st.form("add_user_form"):
                new_u = st.text_input("Tên đăng nhập")
                new_p = st.text_input("Mật khẩu", type="password")
                new_f = st.text_input("Họ tên nhân sự")
                new_e = st.text_input("Email nội bộ")
                new_r = st.selectbox("Phân quyền vai trò", list(ROLE_LABELS.keys()))
                
                if st.form_submit_button("💾 Lưu thành viên"):
                    if any(x["username"] == new_u for x in st.session_state.USERS):
                        st.error("Tên đăng nhập đã tồn tại!")
                    elif new_u and new_p and new_f:
                        st.session_state.USERS.append({
                            "id": st.session_state.next_uid, "username": new_u, "password": _hash(new_p),
                            "fullname": new_f, "email": new_e, "role": new_r, "active": True,
                            "created": datetime.today().strftime("%d/%m/%Y")
                        })
                        st.session_state.next_uid += 1
                        st.success(f"Đã thêm tài khoản {new_f} thành công!")
                        st.rerun()
                    else:
                        st.error("Vui lòng điền đủ thông tin bắt buộc!")

        # Danh sách người dùng hệ thống kèm tính năng Khóa / Mở khóa
        st.subheader("Danh sách nhân sự hiện hành")
        for u_item in st.session_state.USERS:
            u_status = "🟢 Hoạt động" if u_item["active"] else "🔴 Đang bị khoá"
            st.write(f"ID: {u_item['id']} | **{u_item['fullname']}** ({u_item['username']}) - Quyền: `{ROLE_LABELS[u_item['role']]}` | {u_status}")
            
            # Không cho phép tự khóa chính mình
            if u_item["id"] != user["id"]:
                btn_lbl = "🔒 Khóa tài khoản" if u_item["active"] else "🔓 Mở khóa tài khoản"
                if st.button(btn_lbl, key=f"toggle_u_{u_item['id']}_2026"):
                    u_item["active"] = not u_item["active"]
                    st.rerun()

    # ═══════════════════════════════════════════════════════════════════════════
    #  PAGE 5: BÁO CÁO THỐNG KÊ
    # ═══════════════════════════════════════════════════════════════════════════
    elif choice == "📊 Báo cáo":
        st.header("📊 Báo cáo Thống kê Doanh nghiệp")
        
        city_data = {}
        for o in st.session_state.ORDERS: 
            city_data[o["city"]] = city_data.get(o["city"], 0) + o["total"]
            
        city_df = pd.DataFrame(list(city_data.items()), columns=["Thành phố", "Doanh số (VND)"])
        
        st.subheader("Phân bổ doanh số phát triển theo địa lý thị trường")
        st.bar_chart(city_df.set_index("Thành phố"))
        
        # Tính năng xuất file báo cáo giả lập của code gốc
        if st.button("📥 Xuất dữ liệu báo cáo sang định dạng Excel / CSV"):
            st.success("Hệ thống đã xuất tệp dữ liệu 'REPORT_SALES_2026.csv' thành công!")

    # ═══════════════════════════════════════════════════════════════════════════
    #  PAGE 6: HỒ SƠ & THUẬT TOÁN ĐỔI MẬT KHẨU
    # ═══════════════════════════════════════════════════════════════════════════
    elif choice == "⚙️ Hồ sơ":
        st.header("⚙️ Hồ sơ cá nhân nhân sự")
        
        new_fullname = st.text_input("Họ và Tên:", value=user["fullname"])
        new_email = st.text_input("Email liên hệ:", value=user["email"])
        
        if st.button("💾 Cập nhật thông tin"):
            user["fullname"] = new_fullname
            user["email"] = new_email
            st.success("Đã cập nhật dữ liệu hồ sơ nhân sự thành công!")
            st.rerun()
            
        st.divider()
        st.subheader("🔑 Thay đổi mật khẩu bảo mật")
        old_p = st.text_input("Mật khẩu cũ", type="password")
        new_p1 = st.text_input("Mật khẩu mới", type="password")
        new_p2 = st.text_input("Xác nhận mật khẩu mới", type="password")
        
        if st.button("✓ Xác nhận đổi mật khẩu"):
            if user["password"] != _hash(old_p):
                st.error("Mật khẩu cũ nhập vào không chính xác!")
            elif not new_p1:
                st.error("Mật khẩu mới không được bỏ trống!")
            elif new_p1 != new_p2:
                st.error("Mật khẩu xác nhận lại không trùng khớp!")
            elif len(new_p1) < 4:
                st.error("Mật khẩu mới yêu cầu tối thiểu từ 4 ký tự!")
            else:
                user["password"] = _hash(new_p1)
                st.success("Thay đổi mật khẩu tài khoản thành công!")