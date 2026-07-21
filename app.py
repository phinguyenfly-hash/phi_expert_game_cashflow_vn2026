import streamlit as st
import random

# Cấu hình hiển thị rộng tối đa cho màn hình Máy tính
st.set_page_config(page_title="Cashflow PRO - Floating Rates & Amortization", layout="wide")

# Tối ưu CSS giao diện Desktop chuyên nghiệp, rõ ràng
st.markdown("""
    <style>
        .block-container { padding-top: 1.5rem; padding-bottom: 1rem; }
        h1, h2, h3, h4 { margin-top: 0rem; margin-bottom: 0.5rem; }
        .scrollable-box {
            height: 280px;
            overflow-y: auto;
            border: 1px solid #dcdcdc;
            padding: 12px;
            border-radius: 6px;
            background-color: #fdfdfd;
        }
        .metric-box {
            border: 1px solid #c8c8c8;
            padding: 10px 15px;
            border-radius: 6px;
            background-color: #f8f9fa;
            text-align: center;
        }
        .stButton>button {
            border-radius: 4px;
        }
        .warn-box {
            border: 1px solid #f59e0b;
            background-color: #fffbeb;
            padding: 8px 12px;
            border-radius: 6px;
        }
        /* FIX: metric box không còn bị Streamlit cắt chữ (ellipsis) với số tiền lớn */
        .big-metric-box {
            border: 1px solid #c8c8c8;
            padding: 10px 12px;
            border-radius: 6px;
            background-color: #f8f9fa;
            text-align: center;
            min-height: 68px;
        }
        .big-metric-box .m-label {
            font-size: 12px;
            color: #6b7280;
            white-space: normal;
        }
        .big-metric-box .m-value {
            font-size: clamp(15px, 1.6vw, 21px);
            font-weight: 700;
            white-space: normal;
            word-break: break-word;
            line-height: 1.25;
        }
        .crisis-banner {
            border: 2px solid #dc2626;
            background-color: #fef2f2;
            padding: 14px 18px;
            border-radius: 8px;
            margin-bottom: 14px;
        }
        .ai-tip-box {
            border-left: 4px solid #7c3aed;
            padding: 6px 10px;
            margin-bottom: 6px;
            background-color: #faf5ff;
            border-radius: 4px;
            font-size: 13.5px;
        }
        /* Bảng báo cáo tài chính kiểu sổ Kiyosaki: gọn, thẳng hàng, dễ đọc */
        .statement-card {
            border: 1px solid #d1d5db;
            border-radius: 6px;
            overflow: hidden;
            margin-bottom: 10px;
        }
        .statement-card .card-head {
            padding: 6px 10px;
            font-weight: 700;
            font-size: 13.5px;
            color: #fff;
        }
        table.kiyo-table {
            width: 100%;
            border-collapse: collapse;
            font-size: 13px;
            background-color: #ffffff;
        }
        table.kiyo-table td {
            padding: 4px 10px;
            border-bottom: 1px solid #eef0f2;
            white-space: nowrap;
        }
        table.kiyo-table td.desc-col {
            white-space: normal;
            width: 65%;
            color: #374151;
        }
        table.kiyo-table td.val-col {
            text-align: right;
            font-variant-numeric: tabular-nums;
            font-weight: 600;
        }
        table.kiyo-table tr.cat-row td {
            background-color: #f3f4f6;
            font-weight: 700;
            font-size: 11.5px;
            color: #4b5563;
            padding: 3px 10px;
        }
        table.kiyo-table tr.total-row td {
            border-top: 2px solid #374151;
            border-bottom: none;
            font-weight: 800;
            font-size: 13.5px;
            padding-top: 6px;
        }
        table.kiyo-table tr.empty-row td {
            color: #9ca3af;
            font-style: italic;
            font-size: 12px;
        }
        /* Nút mũi tên toggle ô AI cố vấn */
        div[data-testid="stButton"] > button#ai_toggle_btn_container {
            font-weight: 700;
        }
    </style>
""", unsafe_allow_html=True)

def custom_metric_html(label, value, color="#111827"):
    """Hiển thị metric bằng HTML tuỳ biến để KHÔNG bị Streamlit tự động cắt chữ (...) khi cột hẹp."""
    return f"<div class='big-metric-box'><span class='m-label'>{label}</span><br><span class='m-value' style='color:{color};'>{value}</span></div>"

def kiyo_statement_table(header_title, header_color, rows, total_label, total_value, empty_text=None):
    """
    Dựng bảng báo cáo tài chính gọn gàng kiểu sổ CASHFLOW của Robert Kiyosaki.
    rows: list các tuple (mô tả, giá_trị_định_dạng_sẵn) HOẶC ('__CAT__', 'Tên nhóm') cho hàng tiêu đề nhóm.
    """
    html = f"<div class='statement-card'><div class='card-head' style='background-color:{header_color};'>{header_title}</div><table class='kiyo-table'>"
    has_any_item = False
    for row in rows:
        if row[0] == "__CAT__":
            html += f"<tr class='cat-row'><td colspan='2'>{row[1]}</td></tr>"
        else:
            has_any_item = True
            label, value = row
            html += f"<tr><td class='desc-col'>{label}</td><td class='val-col'>{value}</td></tr>"
    if not has_any_item and empty_text:
        html += f"<tr class='empty-row'><td colspan='2'>{empty_text}</td></tr>"
    html += f"<tr class='total-row'><td class='desc-col'>{total_label}</td><td class='val-col'>{total_value}</td></tr>"
    html += "</table></div>"
    return html

st.markdown("<h1 style='text-align: center; color: #0E7490; margin-bottom: 15px;'>📈 CASHFLOW VIỆT NAM PRO - LÃI SUẤT THẢ NỔI VÀ TRẢ GÓP THỰC TẾ</h1>", unsafe_allow_html=True)

# =========================================================
# KHỞI TẠO HỆ THỐNG & ĐỒNG BỘ DỮ LIỆU THỊ TRƯỜNG
# =========================================================
def reset_game():
    st.session_state.money = 300000000  # Vốn ban đầu nâng lên 300 Triệu đ
    st.session_state.asset_list = []
    st.session_state.liability_list = []
    st.session_state.bank_loan_manual = 0
    st.session_state.dice_turns = 0
    # Cấu hình lãi suất cơ sở ban đầu (Thả nổi theo biến động game)
    st.session_state.rate_mortgage = 0.0075  # 0.75%/tháng ban đầu
    st.session_state.rate_credit = 0.013     # 1.3%/tháng ban đầu
    st.session_state.current_turn_data = {"type": "Bắt đầu", "text": "Thị trường tài chính đã mở cửa. Hãy gieo xúc xắc để cập nhật biến động giá!"}
    # FIX #6: theo dõi Net Worth theo thời gian để vẽ biểu đồ xu hướng
    st.session_state.net_worth_history = []
    # FIX #3: cảnh báo / trạng thái nợ xấu khi tiền mặt âm
    st.session_state.bankruptcy_warning = 0
    st.session_state.is_bankrupt = False
    # FIX #2: trạng thái tâm lý thị trường (ảnh hưởng dải giá cổ phiếu & xác suất crash/boom)
    st.session_state.market_sentiment = "normal"  # normal | bull | bear
    # Trạng thái đóng/mở ô AI Cố Vấn (dạng cửa sổ trượt ra/vào)
    st.session_state.ai_panel_open = False

if ('money' not in st.session_state or
        'dice_turns' not in st.session_state or
        'asset_list' not in st.session_state or
        'liability_list' not in st.session_state or
        'rate_mortgage' not in st.session_state or
        'net_worth_history' not in st.session_state):
    reset_game()

# Khởi tạo riêng (không reset toàn bộ ván đang chơi) nếu vừa nâng cấp code
if 'ai_panel_open' not in st.session_state:
    st.session_state.ai_panel_open = False

if st.sidebar.button("🧹 Khởi động lại vòng chơi mới"):
    reset_game()
    st.rerun()

# Cấu hình thu nhập chủ động tại Sidebar
st.sidebar.markdown("### ⚙️ THU NHẬP CHỦ ĐỘNG BAN ĐẦU")
custom_salary = st.sidebar.number_input("💼 Lương hàng tháng (đ):", value=45000000, step=5000000)
custom_living_expense = st.sidebar.number_input("📉 Chi phí sinh hoạt (đ):", value=22000000, step=1000000)

st.sidebar.markdown("### 🏦 BIÊN ĐỘ LÃI SUẤT HIỆN TẠI")
st.sidebar.info(f"• Lãi thế chấp BĐS: {st.session_state.rate_mortgage*12*100:.1f}%/năm ({st.session_state.rate_mortgage*100:.2f}%/tháng)\n\n• Lãi tín dụng/Thấu chi: {st.session_state.rate_credit*12*100:.1f}%/năm ({st.session_state.rate_credit*100:.2f}%/tháng)")

sentiment_label = {"normal": "🟡 Trung tính", "bull": "🟢 Thị trường Hưng phấn (Bull)", "bear": "🔴 Thị trường Suy thoái (Bear)"}
st.sidebar.markdown("### 🌡️ TÂM LÝ THỊ TRƯỜNG")
st.sidebar.warning(sentiment_label[st.session_state.market_sentiment])

# FIX #3: cảnh báo phá sản nếu tiền mặt âm kéo dài
if st.session_state.is_bankrupt:
    st.sidebar.error("💀 BẠN ĐÃ VỠ NỢ! Ngân hàng đã siết toàn bộ tài sản thế chấp. Hãy khởi động lại vòng chơi mới.")
elif st.session_state.money < 0:
    st.sidebar.error(f"⚠️ VÍ TIỀN MẶT ĐANG ÂM! ({st.session_state.bankruptcy_warning}/3 lượt) — Nếu âm tiền mặt 3 lượt liên tiếp, bạn sẽ vỡ nợ và bị siết tài sản thế chấp!")

# =========================================================
# CẬP NHẬT CHI PHÍ TRẢ GÓP (GỐC + LÃI THẢ NỔI) VÀ CASHFLOW
# =========================================================
# 1. Chi phí lãi vay tín dụng ngắn hạn (Không tài sản đảm bảo)
interest_expense_bank = int(st.session_state.bank_loan_manual * st.session_state.rate_credit)

# 2. Chi phí BĐS Thế chấp: Lãi thả nổi + Trả gốc bắt buộc 0.5% tổng dư nợ mỗi tháng
total_mortgage_debt = sum(item.get('debt_amount', 0) for item in st.session_state.liability_list)
interest_expense_mortgage = int(total_mortgage_debt * st.session_state.rate_mortgage)
principal_pay_mortgage = int(total_mortgage_debt * 0.005)  # Trả gốc 0.5%/tháng
total_housing_expense = interest_expense_mortgage + principal_pay_mortgage

total_passive_income = sum(item.get('passive', 0) for item in st.session_state.asset_list)
total_expenses = custom_living_expense + interest_expense_bank + total_housing_expense
total_income = custom_salary + total_passive_income
cashflow = total_income - total_expenses

# FIX #6: Tính Net Worth (Tài sản ròng) = Tiền mặt + Giá trị tài sản - Tổng nợ
def estimate_asset_value(item):
    """Ước tính giá trị hiện tại của 1 tài sản (theo giá vốn mua, vì game không luôn có giá thị trường realtime)."""
    if 'qty' in item:
        return item['qty'] * item.get('buy_price', 0)
    return item.get('buy_price', item.get('passive', 0) * 100)  # fallback thô nếu thiếu dữ liệu

total_asset_value = sum(estimate_asset_value(i) for i in st.session_state.asset_list)
total_debt = st.session_state.bank_loan_manual + total_mortgage_debt
net_worth = st.session_state.money + total_asset_value - total_debt

# =========================================================
# CẢNH BÁO KHẨN CẤP TOÀN MÀN HÌNH KHI VÍ TIỀN MẶT ÂM
# (Yêu cầu phải xử lý ngay, không thể bỏ qua/ẩn đi)
# =========================================================
if st.session_state.is_bankrupt:
    st.markdown(
        "<div class='crisis-banner'><h4 style='color:#dc2626;margin:0;'>💀 VỠ NỢ — TRÒ CHƠI KẾT THÚC</h4>"
        "<p style='margin:6px 0 0 0;'>Ví tiền mặt đã âm liên tục 3 lượt. Ngân hàng đã siết toàn bộ tài sản thế chấp. "
        "Hãy bấm <b>'🧹 Khởi động lại vòng chơi mới'</b> ở thanh bên trái để rút kinh nghiệm và chơi lại.</p></div>",
        unsafe_allow_html=True
    )
elif st.session_state.money < 0:
    st.markdown(
        f"<div class='crisis-banner'><h4 style='color:#dc2626;margin:0;'>🚨 VÍ TIỀN MẶT ĐANG ÂM {abs(st.session_state.money):,} đ — CẦN XỬ LÝ NGAY!</h4>"
        f"<p style='margin:6px 0 0 0;'>Còn <b>{3 - st.session_state.bankruptcy_warning}/3 lượt</b> trước khi bị coi là vỡ nợ và bị ngân hàng siết tài sản thế chấp. "
        f"Hãy đưa ví về dương bằng cách: bán bớt tài sản thanh khoản (cổ phiếu/vàng), tạm dừng đầu tư mới, hoặc vay khẩn cấp bên dưới.</p></div>",
        unsafe_allow_html=True
    )
    crisis_col1, crisis_col2 = st.columns([1, 2])
    with crisis_col1:
        emergency_amount = abs(st.session_state.money) + max(int(total_expenses * 0.1), 5000000)
        st.markdown(f"💵 Số tiền vay khẩn cấp đề xuất: **{emergency_amount:,} đ** (đã gồm đệm 10% chi phí tháng, trừ phí xử lý nhanh 3%)")
        if st.button("🚨 VAY KHẨN CẤP ĐỂ CÂN BẰNG VÍ NGAY", type="primary", use_container_width=True):
            fee = int(emergency_amount * 0.03)
            st.session_state.money += (emergency_amount - fee)
            st.session_state.bank_loan_manual += emergency_amount
            st.rerun()
    with crisis_col2:
        st.caption("⚠️ Đây là giải pháp tình thế: khoản vay này sẽ làm tăng chi phí lãi vay tín dụng hàng tháng của bạn (theo lãi suất tín dụng hiện tại). Xem thêm gợi ý chi tiết ở ô 🤖 AI CỐ VẤN bên phải.")

# =========================================================
# GIAO DIỆN CHÍNH [BÁO CÁO CÂN ĐỐI | KHU ĐIỀU KHIỂN | AI CỐ VẤN dạng cửa sổ trượt]
# =========================================================
ai_ratio = 0.95 if st.session_state.ai_panel_open else 0.14
col_statement, col_action, col_ai = st.columns([1.3, 1.0, ai_ratio])

with col_statement:
    st.markdown("### 📑 BÁO CÁO TÀI CHÍNH & DANH MỤC ĐẦU TƯ")
    st.caption("Định dạng bảng gọn kiểu sổ tài chính CASHFLOW — mỗi dòng là một khoản, số tiền luôn thẳng hàng bên phải.")

    c1, c2 = st.columns(2)
    with c1:
        income_rows = [("💼 Lương chủ động ổn định", f"{custom_salary:,} đ")]
        if not st.session_state.asset_list:
            pass  # sẽ hiện empty_text
        else:
            for item in st.session_state.asset_list:
                p_val = item.get('passive', 0)
                qty_str = f" ({item['qty']:,}đv)" if 'qty' in item else ""
                income_rows.append((f"↳ [{item['display_type']}] {item['name']}{qty_str}", f"+{p_val:,} đ"))
        st.markdown(
            kiyo_statement_table(
                "🏦 THU NHẬP (INCOME)", "#0891b2",
                income_rows,
                "👉 TỔNG THU NHẬP", f"{total_income:,} đ",
                empty_text="↳ Danh mục hiện tại chưa tạo ra dòng tiền thụ động."
            ), unsafe_allow_html=True
        )

    with c2:
        expense_rows = [
            ("🏠 Chi phí sinh hoạt cố định", f"{custom_living_expense:,} đ"),
            ("💳 Lãi vay tín dụng/thấu chi", f"{interest_expense_bank:,} đ"),
            ("🏡 Lãi thế chấp BĐS (thả nổi)", f"{interest_expense_mortgage:,} đ"),
            ("🏡 Trả gốc BĐS (0.5%/tháng)", f"{principal_pay_mortgage:,} đ"),
        ]
        st.markdown(
            kiyo_statement_table(
                "📉 CHI PHÍ HÀNG THÁNG (EXPENSES)", "#ea580c",
                expense_rows,
                "👉 TỔNG CHI PHÍ", f"{total_expenses:,} đ"
            ), unsafe_allow_html=True
        )
        st.caption("ℹ️ Số liệu *lý thuyết/tháng*. Tiền mặt & nợ gốc chỉ thực sự thay đổi khi rút trúng thẻ 💵 Payday.")

    c3, c4 = st.columns(2)
    with c3:
        asset_rows = []
        cat_defs = [('bds_nen', '🏢 ĐẤT NỀN LÃI VỐN'), ('bds_thuely', '🏠 THUÊ & CHO THUÊ LẠI'),
                    ('bds_nha', '🏪 BĐS MUA NHÀ DÒNG TIỀN'), ('kinhdoanh', '💼 KHỞI NGHIỆP'),
                    ('cophieu', '📈 CHỨNG KHOÁN'), ('vang', '✨ VÀNG TÍCH SẢN')]
        for cat, title in cat_defs:
            items = [i for i in st.session_state.asset_list if i.get('type') == cat]
            if not items:
                continue
            asset_rows.append(("__CAT__", title))
            for i in items:
                qty_txt = f" x{i['qty']}đv" if 'qty' in i else ""
                asset_rows.append((f"{i['name']}{qty_txt}", f"+{i['passive']:,} đ"))
        st.markdown(
            kiyo_statement_table(
                "💎 SỔ SỞ HỮU TÀI SẢN (ASSETS)", "#16a34a",
                asset_rows,
                "TỔNG GIÁ TRỊ (ước tính)", f"{total_asset_value:,} đ",
                empty_text="Danh mục tài sản hiện đang trống."
            ), unsafe_allow_html=True
        )

    with c4:
        liability_rows = []
        if st.session_state.bank_loan_manual > 0:
            liability_rows.append(("💳 Vay tín dụng/thấu chi", f"{st.session_state.bank_loan_manual:,} đ"))
        if st.session_state.liability_list:
            liability_rows.append(("__CAT__", "🏡 THẾ CHẤP BẤT ĐỘNG SẢN"))
            for item in st.session_state.liability_list:
                liability_rows.append((f"Thế chấp: {item['name']}", f"{item['debt_amount']:,} đ"))
        st.markdown(
            kiyo_statement_table(
                "📑 DANH MỤC NỢ PHẢI TRẢ (LIABILITIES)", "#dc2626",
                liability_rows,
                "TỔNG NỢ", f"{total_debt:,} đ",
                empty_text="Không có dư nợ nào."
            ), unsafe_allow_html=True
        )

    # FIX #6: Bảng Net Worth + biểu đồ xu hướng
    st.markdown("<h4 style='color:#7c3aed;margin-top:6px;'>📊 TÀI SẢN RÒNG (NET WORTH) — CHỈ SỐ QUAN TRỌNG NHẤT</h4>", unsafe_allow_html=True)
    nw1, nw2, nw3, nw4 = st.columns(4)
    money_color = "#dc2626" if st.session_state.money < 0 else "#111827"
    with nw1:
        st.markdown(custom_metric_html("Tiền mặt", f"{st.session_state.money:,} đ", money_color), unsafe_allow_html=True)
    with nw2:
        st.markdown(custom_metric_html("Giá trị tài sản (ước tính)", f"{total_asset_value:,} đ"), unsafe_allow_html=True)
    with nw3:
        st.markdown(custom_metric_html("Tổng nợ", f"-{total_debt:,} đ", "#dc2626"), unsafe_allow_html=True)
    with nw4:
        nw_color = "#16a34a" if net_worth >= 0 else "#dc2626"
        st.markdown(custom_metric_html("💎 NET WORTH", f"{net_worth:,} đ", nw_color), unsafe_allow_html=True)
    if len(st.session_state.net_worth_history) >= 2:
        st.line_chart(st.session_state.net_worth_history, height=180)
    else:
        st.caption("Net Worth sẽ được vẽ biểu đồ xu hướng sau khi bạn thực hiện thêm vài lượt chơi.")

# ---------------------------------------------------------
# CỘT PHẢI: KHU VỰC ĐIỀU KHIỂN BÀN CHƠI
# ---------------------------------------------------------
with col_action:
    st.markdown("### 🎲 BÀN ĐIỀU KHIỂN CHÍNH")
    cs1, cs2, cs3 = st.columns(3)
    with cs1:
        st.markdown(custom_metric_html("🔄 SỐ LƯỢT QUAY", f"{st.session_state.dice_turns} lượt"), unsafe_allow_html=True)
    with cs2:
        cash_color = "#dc2626" if st.session_state.money < 0 else "#111827"
        st.markdown(custom_metric_html("💰 TIỀN MẶT TRONG VÍ", f"{st.session_state.money:,} đ", cash_color), unsafe_allow_html=True)
    with cs3:
        cf_color = "#16a34a" if cashflow >= 0 else "#dc2626"
        st.markdown(custom_metric_html("💵 CASHFLOW THÁNG", f"{cashflow:,} đ", cf_color), unsafe_allow_html=True)

    st.markdown("<div style='margin-top: 8px;'></div>", unsafe_allow_html=True)
    m_col1, m_col2 = st.columns(2)
    with m_col1:
        st.markdown(f"<div class='metric-box'><span style='font-size:11px;color:gray;'>THU NHẬP THỤ ĐỘNG</span><br><b style='font-size:16px;color:#16a34a;'>{total_passive_income:,} đ</b></div>", unsafe_allow_html=True)
    with m_col2:
        # FIX #7: mục tiêu tự do tài chính mặc định = chi phí thực tế (đúng bản chất "thoát rat race")
        use_expense_target = st.checkbox("🎯 Dùng chi phí hiện tại làm mục tiêu (chuẩn Kiyosaki)", value=True)
        if use_expense_target:
            target_input = total_expenses if total_expenses > 0 else 1
            st.caption(f"Mục tiêu tự động = Tổng chi phí thực tế: {target_input:,} đ/tháng")
        else:
            target_input = st.number_input("🎯 MỤC TIÊU TỰ ĐẦU TƯ THỤ ĐỘNG:", min_value=0, value=40000000, step=5000000)

    goal_status = min(int((total_passive_income / target_input) * 100), 100) if target_input > 0 else 100
    st.progress(goal_status / 100)
    if goal_status >= 100 and target_input > 0:
        st.balloons()
        st.success("🎉 Bạn đã đạt trạng thái tự do tài chính trên thị trường thực tế! (Thu nhập thụ động ≥ Chi phí)")

    st.markdown("<hr style='margin: 8px 0;'>", unsafe_allow_html=True)
    tab_event, tab_bank_desk = st.tabs(["🎯 Sàn Giao Dịch Cơ Hội", "🏦 Tín Dụng & Vay Vốn"])

    with tab_event:
        if st.button("🎲 TUNG XÚC XẮC THỊ TRƯỜNG", use_container_width=True, type="primary"):
            st.session_state.dice_turns += 1
            dice_num = random.randint(1, 6)

            # --- KHỞI TẠO MA TRẬN CƠ HỘI THEO NHÓM — MỖI NHÓM CÓ XÁC SUẤT BẰNG NHAU ---
            # (Trước đây BĐS chiếm 4/9 "ô" cấp cao nhất trong khi Cổ phiếu chỉ có 1/9 → BĐS ra nhiều
            #  gấp ~4 lần Cổ phiếu. Giờ gộp toàn bộ BĐS thành 1 NHÓM DUY NHẤT, ngang hàng với Cổ phiếu,
            #  Khởi nghiệp, Vĩ mô, Sự kiện thị trường, Payday, Doodad → mỗi nhóm đều có xác suất 1/7.)
            category_pool = {
                # NHÓM 1: SỰ KIỆN VĨ MÔ — BIẾN ĐỘNG LÃI SUẤT THẢ NỔI
                "macro": [
                    {"type": "Vĩ mô Ngân hàng", "name": "Ngân hàng Nhà nước tăng lãi suất điều hành", "detail": "Lạm phát có dấu hiệu tăng nhiệt! Ngân hàng Nhà nước siết chặt dòng tiền. Lập tức: Lãi suất vay mua nhà tăng lên **1.0%/tháng** (~12%/năm), Lãi vay tín dụng tăng vọt lên **1.6%/tháng** (~19.2%/năm).", "card_mode": "rate_change", "new_mortgage": 0.01, "new_credit": 0.016, "sentiment": "bear"},
                    {"type": "Vĩ mô Ngân hàng", "name": "Nới lỏng chính sách tiền tệ, giảm lãi suất", "detail": "Hỗ trợ doanh nghiệp phục hồi kinh tế. Ngân hàng đồng loạt hạ lãi suất vay. Lập tức: Lãi suất thế chấp giảm xuống **0.6%/tháng** (~7.2%/năm), Lãi vay tín dụng/thấu chi hạ về **1.1%/tháng**.", "card_mode": "rate_change", "new_mortgage": 0.006, "new_credit": 0.011, "sentiment": "bull"},
                    {"type": "Vĩ mô Ngân hàng", "name": "Thị trường bất động sản gặp áp lực thanh khoản", "detail": "Các ngân hàng thương mại tăng nhẹ biên độ thả nổi BĐS để bù đắp rủi ro. Lãi suất thế chấp tăng lên **0.85%/tháng**. Lãi suất tín dụng giữ nguyên.", "card_mode": "rate_change", "new_mortgage": 0.0085, "new_credit": 0.013, "sentiment": "bear"},
                    {"type": "Vĩ mô Ngân hàng", "name": "⚠️ KHỦNG HOẢNG TÍN DỤNG: NHNN siết chặt khẩn cấp", "detail": "Lạm phát phi mã ngoài tầm kiểm soát! Ngân hàng Nhà nước tăng sốc lãi suất điều hành để cứu tiền đồng. Lãi thế chấp BĐS vọt lên **1.4%/tháng** (~16.8%/năm), Lãi tín dụng lên tới **2.2%/tháng** (~26.4%/năm). Nhà đầu tư đòn bẩy cao sẽ chịu áp lực rất lớn!", "card_mode": "rate_change", "new_mortgage": 0.014, "new_credit": 0.022, "sentiment": "bear"},
                    {"type": "Vĩ mô Ngân hàng", "name": "Ổn định vĩ mô, lãi suất trở lại mặt bằng chung", "detail": "Nền kinh tế ổn định trở lại. Lãi suất được điều chỉnh về mức trung bình dài hạn: Thế chấp **0.75%/tháng**, Tín dụng **1.3%/tháng**.", "card_mode": "rate_change", "new_mortgage": 0.0075, "new_credit": 0.013, "sentiment": "normal"},
                ],

                # NHÓM 2: BẤT ĐỘNG SẢN (gộp Đất nền + Thuê&Cho thuê + Mua nhà thành 1 nhóm duy nhất)
                "real_estate": [
                    {"type": "BĐS Đất nền", "name": "Đất nền sổ đỏ Nhơn Trạch (Đồng Nai)", "detail": "Giá thị trường hôm nay: 800.000.000 đ. Kỳ vọng tăng trưởng sóng hạ tầng sân bay.", "cost": 800000000, "passive": 0, "card_mode": "buy_fixed", "asset_cat": "bds_nen", "display_type": "ĐẤT NỀN"},
                    {"type": "BĐS Đất nền", "name": "Đất nền vùng ven Bến Cát (Bình Dương)", "detail": "Giá bán cắt lỗ sâu do chủ ngộp ngân hàng: 600.000.000 đ. Vị trí tốt gần KCN lớn.", "cost": 600000000, "passive": 0, "card_mode": "buy_fixed", "asset_cat": "bds_nen", "display_type": "ĐẤT NỀN"},
                    {"type": "Thuê & Cho thuê", "name": "Thuê căn hộ 3PN ngăn phòng làm CHDV (Quận 9)", "detail": "Vốn cải tạo setup nội thất: 90.000.000 đ. Dòng tiền thuê chênh lệch thu về ròng cố định: +6.500.000 đ/tháng.", "cost": 90000000, "passive": 6500000, "card_mode": "buy_fixed", "asset_cat": "bds_thuely", "display_type": "RENT-TO-RENT"},
                    {"type": "Thuê & Cho thuê", "name": "Thuê nhà nguyên căn làm CHDV cao cấp (Quận 2)", "detail": "Chi phí ký quỹ cọc và trang trí sửa sang phòng: 160.000.000 đ. Dòng tiền ròng: +12.000.000 đ/tháng.", "cost": 160000000, "passive": 12000000, "card_mode": "buy_fixed", "asset_cat": "bds_thuely", "display_type": "RENT-TO-RENT"},
                    {"type": "BĐS Mua Nhà", "name": "Nhà phố sổ hồng riêng P.5 (Quận 8)", "detail": "Giá 3.2 Tỷ đ. Ngân hàng cho vay thế chấp dài hạn 70% (2.24 Tỷ đ). Vốn đối ứng cần chi mặt ngay: 960.000.000 đ. Dòng tiền thuê thu về: +7.000.000 đ/tháng.", "cost": 960000000, "debt": 2240000000, "passive": 7000000, "card_mode": "buy_fixed", "asset_cat": "bds_nha", "display_type": "BĐS NHÀ PHỐ"},
                    {"type": "BĐS Mua Nhà", "name": "Căn hộ 2PN Vinhomes Grand Park (Quận 9)", "detail": "Giá 2.4 Tỷ đ. Ngân hàng giải ngân vay thế chấp 75% (1.8 Tỷ đ). Vốn mặt cần đóng: 600.000.000 đ. Dòng tiền thuê ròng: +4.500.000 đ/tháng.", "cost": 600000000, "debt": 1800000000, "passive": 4500000, "card_mode": "buy_fixed", "asset_cat": "bds_nha", "display_type": "CĂN HỘ CHUNG CƯ"},
                ],

                # NHÓM 3: CỔ PHIẾU VN30 — giờ có xác suất NGANG HÀNG với BĐS (không còn bị lấn át)
                "stocks": [
                    {"type": "Chứng khoán", "name": "Cổ phiếu FPT (Tập đoàn FPT)",
                     "prices_normal": [70000, 85000, 95000, 110000, 120000, 135000, 145000, 160000, 170000],
                     "prices_bull": [120000, 135000, 145000, 160000, 170000, 185000, 195000, 210000, 220000, 245000],
                     "prices_bear": [30000, 38000, 45000, 55000, 65000, 72000, 80000, 88000, 95000, 105000],
                     "passive_unit": 600, "asset_cat": "cophieu"},
                    {"type": "Chứng khoán", "name": "Cổ phiếu HPG (Tập đoàn Hòa Phát)",
                     "prices_normal": [18000, 21000, 24000, 27000, 30000, 34000, 38000, 42000, 45000],
                     "prices_bull": [30000, 34000, 38000, 42000, 45000, 50000, 55000, 60000, 65000, 75000],
                     "prices_bear": [7000, 9000, 12000, 14000, 16000, 18000, 20000, 22000, 24000, 28000],
                     "passive_unit": 200, "asset_cat": "cophieu"},
                    {"type": "Chứng khoán", "name": "Cổ phiếu VNM (Vinamilk)",
                     "prices_normal": [55000, 62000, 68000, 75000, 82000, 88000, 95000, 100000],
                     "prices_bull": [82000, 88000, 95000, 100000, 108000, 115000, 122000, 130000, 135000],
                     "prices_bear": [28000, 34000, 40000, 46000, 52000, 58000, 64000, 70000],
                     "passive_unit": 450, "asset_cat": "cophieu"},
                    {"type": "Chứng khoán", "name": "Cổ phiếu VCB (Vietcombank)",
                     "prices_normal": [75000, 82000, 88000, 95000, 102000, 108000, 115000, 122000, 125000],
                     "prices_bull": [108000, 115000, 122000, 130000, 138000, 145000, 152000, 160000],
                     "prices_bear": [40000, 48000, 55000, 62000, 68000, 75000, 82000, 88000, 95000],
                     "passive_unit": 500, "asset_cat": "cophieu"},
                    {"type": "Chứng khoán", "name": "Cổ phiếu SSI (Chứng khoán SSI)",
                     "prices_normal": [20000, 24000, 28000, 32000, 36000, 40000, 44000, 48000, 52000],
                     "prices_bull": [36000, 40000, 44000, 48000, 52000, 58000, 62000, 68000],
                     "prices_bear": [8000, 11000, 14000, 17000, 20000, 23000, 26000, 30000],
                     "passive_unit": 250, "asset_cat": "cophieu"},
                ],

                # NHÓM 4: MÔ HÌNH KHỞI NGHIỆP — mở rộng đa dạng vốn & dòng tiền
                "business": [
                    {"type": "Khởi nghiệp", "name": "Hợp tác mở quán Cà phê nhượng quyền", "detail": "Góp vốn cùng đối tác mở Kiot cà phê thương hiệu. Vốn góp mặt: 80.000.000 đ. Dòng tiền chia cổ tức định kỳ: +5.000.000 đ/tháng.", "cost": 80000000, "passive": 5000000, "card_mode": "buy_fixed", "asset_cat": "kinhdoanh", "display_type": "HỢP TÁC KINH DOANH"},
                    {"type": "Khởi nghiệp", "name": "Cửa hàng tiện lợi nhượng quyền 24/7", "detail": "Vốn nhượng quyền + setup ban đầu: 150.000.000 đ. Dòng tiền chia lợi nhuận ròng hàng tháng: +9.000.000 đ/tháng.", "cost": 150000000, "passive": 9000000, "card_mode": "buy_fixed", "asset_cat": "kinhdoanh", "display_type": "HỢP TÁC KINH DOANH"},
                    {"type": "Khởi nghiệp", "name": "Tiệm trà sữa nhượng quyền khu vực trường học", "detail": "Vốn setup mặt bằng + máy móc: 100.000.000 đ. Dòng tiền chia lợi nhuận: +6.000.000 đ/tháng.", "cost": 100000000, "passive": 6000000, "card_mode": "buy_fixed", "asset_cat": "kinhdoanh", "display_type": "HỢP TÁC KINH DOANH"},
                    {"type": "Khởi nghiệp", "name": "Tiệm giặt ủi tự động (Laundromat)", "detail": "Vốn đầu tư máy giặt sấy công nghiệp: 220.000.000 đ. Mô hình ít nhân sự, dòng tiền ổn định: +13.000.000 đ/tháng.", "cost": 220000000, "passive": 13000000, "card_mode": "buy_fixed", "asset_cat": "kinhdoanh", "display_type": "HỢP TÁC KINH DOANH"},
                    {"type": "Khởi nghiệp", "name": "Góp vốn Salon tóc - spa nhượng quyền", "detail": "Vốn góp cùng đối tác vận hành: 130.000.000 đ. Dòng tiền chia lợi nhuận định kỳ: +7.500.000 đ/tháng.", "cost": 130000000, "passive": 7500000, "card_mode": "buy_fixed", "asset_cat": "kinhdoanh", "display_type": "HỢP TÁC KINH DOANH"},
                    {"type": "Khởi nghiệp", "name": "Phòng Gym mini khu dân cư", "detail": "Vốn đầu tư trang thiết bị + mặt bằng: 350.000.000 đ. Dòng tiền chia lợi nhuận từ hội viên: +18.000.000 đ/tháng.", "cost": 350000000, "passive": 18000000, "card_mode": "buy_fixed", "asset_cat": "kinhdoanh", "display_type": "HỢP TÁC KINH DOANH"},
                ],

                # NHÓM 5: SỰ KIỆN THANH LÝ/BIẾN ĐỘNG THỊ TRƯỜNG (lãi hoặc lỗ) — cả BĐS lẫn Cổ phiếu
                "market_event": [
                    {"type": "Biến động Thị trường", "name": "Cú hích Quy hoạch & Hạ tầng đồng bộ", "detail": "Bất động sản Đất Nền dậy sóng! Toàn bộ Đất nền vùng ven được săn lùng. Bạn được quyền chốt lời BÁN RA tất cả đất nền đang có với giá **GẤP 2.5 LẦN** giá trị lúc mua mặt!", "factor": 2.5, "target_cat": "bds_nen", "card_mode": "market_crash_boom", "is_crash": False},
                    {"type": "Biến động Thị trường", "name": "🔥 Sốt đất nhẹ, thanh khoản cải thiện", "detail": "Tâm lý thị trường tích cực trở lại. Nếu bán ra đất nền lúc này, bạn thu về **GẤP 1.4 LẦN** giá trị mua vào.", "factor": 1.4, "target_cat": "bds_nen", "card_mode": "market_crash_boom", "is_crash": False},
                    {"type": "Biến động Thị trường", "name": "📉 Đất nền đóng băng thanh khoản, buộc cắt lỗ", "detail": "Thị trường đất nền rơi vào trầm lắng kéo dài, nhà đầu tư tháo chạy. Nếu buộc phải bán ra ngay lúc này để thu hồi vốn, bạn chỉ nhận được **60% giá trị mua vào** (lỗ 40%)!", "factor": 0.6, "target_cat": "bds_nen", "card_mode": "market_crash_boom", "is_crash": True},
                    {"type": "Biến động Thị trường", "name": "📉 Chung cư/Nhà phố mất giá do dư cung", "detail": "Nguồn cung căn hộ dư thừa cục bộ khiến giá thứ cấp giảm. Nếu bán tháo BĐS dòng tiền lúc này, bạn chỉ thu về **75% giá trị vốn đối ứng** đã bỏ ra ban đầu (chưa kể vẫn phải tất toán nợ thế chấp còn lại).", "factor": 0.75, "target_cat": "bds_nha", "card_mode": "market_crash_boom", "is_crash": True},
                    {"type": "Biến động Thị trường", "name": "🚀 Sóng cổ phiếu công nghệ & ngân hàng bùng nổ", "detail": "Dòng tiền khối ngoại đổ mạnh vào thị trường chứng khoán! Nếu chốt lời toàn bộ cổ phiếu đang nắm giữ ngay lúc này, bạn thu về **GẤP 1.6 LẦN** giá vốn trung bình.", "factor": 1.6, "target_cat": "cophieu", "card_mode": "market_crash_boom", "is_crash": False},
                    {"type": "Biến động Thị trường", "name": "📉 Thị trường chứng khoán điều chỉnh sốc (Sell-off)", "detail": "Áp lực bán tháo lan rộng toàn thị trường do tin xấu vĩ mô. Nếu buộc phải bán cắt lỗ cổ phiếu đang nắm giữ ngay lúc này, bạn chỉ thu về **65% giá vốn trung bình** (lỗ 35%)!", "factor": 0.65, "target_cat": "cophieu", "card_mode": "market_crash_boom", "is_crash": True},
                ],

                # NHÓM 6: PAYDAY (KỲ NHẬN LƯƠNG & KHẤU TRỪ TỰ ĐỘNG)
                "payday": [
                    {"type": "Ngày nhận lương", "name": "Payday", "detail": "Đến kỳ kế toán dòng tiền định kỳ. Hệ thống sẽ cộng Cashflow dương (hoặc trừ nếu âm) vào số dư ví của bạn, đồng thời **tự động trích tiền khấu trừ 0.5% dư nợ gốc** vào các khoản thế chấp của bạn.", "card_mode": "luong"},
                ],

                # NHÓM 7: DOODAD — chi phí bất ngờ ngoài kế hoạch
                "doodad": [
                    {"type": "Doodad - Chi phí bất ngờ", "name": "🚑 Người thân nhập viện đột xuất", "detail": "Một thành viên trong gia đình cần điều trị y tế khẩn cấp. Bạn phải chi trả ngay lập tức từ tiền mặt trong ví.", "amount": 35000000, "card_mode": "doodad_expense"},
                    {"type": "Doodad - Chi phí bất ngờ", "name": "🚗 Xe hư hỏng nặng cần sửa gấp", "detail": "Phương tiện đi lại chính gặp sự cố lớn, buộc phải sửa chữa ngay để không ảnh hưởng công việc.", "amount": 15000000, "card_mode": "doodad_expense"},
                    {"type": "Doodad - Chi phí bất ngờ", "name": "🏠 Sự cố hư hỏng nhà ở đang thuê/sở hữu", "detail": "Hệ thống điện nước tại nơi ở gặp sự cố nghiêm trọng, cần sửa chữa khẩn cấp.", "amount": 20000000, "card_mode": "doodad_expense"},
                    {"type": "Doodad - Chi phí bất ngờ", "name": "👶 Chi phí phát sinh nuôi con", "detail": "Phát sinh chi phí học tập/y tế ngoài kế hoạch cho con cái.", "amount": 25000000, "card_mode": "doodad_expense"},
                    {"type": "Doodad - Chi phí bất ngờ", "name": "📱 Thiết bị làm việc hư hỏng cần thay gấp", "detail": "Laptop/điện thoại phục vụ công việc chính bị hỏng nặng, phải mua thiết bị mới ngay để duy trì thu nhập.", "amount": 18000000, "card_mode": "doodad_expense"},
                    {"type": "Doodad - Chi phí bất ngờ", "name": "🧾 Truy thu thuế/phí phát sinh ngoài kế hoạch", "detail": "Cơ quan thuế yêu cầu bổ sung một khoản nghĩa vụ tài chính chưa được dự trù trước đó.", "amount": 22000000, "card_mode": "doodad_expense"},
                    {"type": "Doodad - Chi phí bất ngờ", "name": "✈️ Sự kiện gia đình đột xuất (đám cưới/tang lễ ở xa)", "detail": "Cần di chuyển gấp và chi trả các khoản phát sinh cho sự kiện quan trọng của gia đình/họ hàng.", "amount": 12000000, "card_mode": "doodad_expense"},
                    {"type": "Cơ hội bất ngờ", "name": "🎁 Thưởng nóng / Trúng số nhỏ", "detail": "Một khoản thu nhập bất ngờ ngoài kế hoạch đã về tới ví của bạn!", "amount": -20000000, "card_mode": "doodad_expense"},
                    {"type": "Cơ hội bất ngờ", "name": "💵 Hoàn thuế thu nhập cá nhân", "detail": "Bạn vừa nhận được khoản hoàn thuế từ quyết toán thuế thu nhập cá nhân năm trước.", "amount": -12000000, "card_mode": "doodad_expense"},
                ],
            }

            # FIX: chọn NHÓM trước (mỗi nhóm xác suất bằng nhau ~14.3%), rồi mới chọn thẻ cụ thể trong nhóm
            picked_category = random.choice(list(category_pool.keys()))
            picked = random.choice(category_pool[picked_category])

            if "prices_normal" in picked:
                # FIX #2: chọn dải giá theo tâm lý thị trường hiện tại
                sentiment_key = f"prices_{st.session_state.market_sentiment}"
                price_pool = picked.get(sentiment_key, picked["prices_normal"])
                current_market_price = random.choice(price_pool)
                picked["cost"] = current_market_price
                picked["detail"] = f"[Tâm lý thị trường: {sentiment_label[st.session_state.market_sentiment]}] Giá thị trường hôm nay: {current_market_price:,} đ / đơn vị. Mức cổ tức nhận về trên mỗi đơn vị nắm giữ: +{picked['passive_unit']:,} đ."
                picked["card_mode"] = "variable_market"

            st.session_state.current_turn_data = {"type": picked["type"], "name": picked["name"], "card": picked, "dice": dice_num}

            # Xử lý sự kiện tăng/giảm lãi suất + cập nhật tâm lý thị trường ngay lập tức khi rút thẻ
            if picked["card_mode"] == "rate_change":
                st.session_state.rate_mortgage = picked["new_mortgage"]
                st.session_state.rate_credit = picked["new_credit"]
                st.session_state.market_sentiment = picked.get("sentiment", "normal")

            # Xử lý ngày Payday (Cộng/trừ tiền mặt theo cashflow thực tế và tự động trừ bớt nợ gốc BĐS)
            if picked["card_mode"] == "luong":
                st.session_state.money += cashflow
                for item in st.session_state.liability_list:
                    deduct_amount = int(item["debt_amount"] * 0.005)
                    item["debt_amount"] -= deduct_amount
                st.session_state.liability_list = [i for i in st.session_state.liability_list if i["debt_amount"] > 0]

            # FIX #4: xử lý Doodad ngay lập tức (bắt buộc, không có lựa chọn — đúng tinh thần "bất ngờ")
            if picked["card_mode"] == "doodad_expense":
                st.session_state.money -= picked["amount"]

            # FIX #3: kiểm tra & cập nhật trạng thái phá sản sau mỗi lượt có biến động tiền mặt
            if st.session_state.money < 0:
                st.session_state.bankruptcy_warning += 1
            else:
                st.session_state.bankruptcy_warning = 0
            if st.session_state.bankruptcy_warning >= 3:
                st.session_state.is_bankrupt = True

            # FIX #6: lưu lại Net Worth của lượt này vào lịch sử để vẽ biểu đồ
            new_asset_value = sum(estimate_asset_value(i) for i in st.session_state.asset_list)
            new_total_debt = st.session_state.bank_loan_manual + sum(l["debt_amount"] for l in st.session_state.liability_list)
            st.session_state.net_worth_history.append(st.session_state.money + new_asset_value - new_total_debt)

        turn = st.session_state.current_turn_data
        if "dice" in turn:
            st.markdown(f"🎲 Xúc xắc lượt **#{st.session_state.dice_turns}**: **{turn['dice']} nút**")
        st.markdown(f"💼 **Phân hệ danh mục:** `{turn['type']}`")
        st.markdown(f"### {turn.get('name', '')}")

        if "card" in turn:
            card = turn["card"]
            st.info(card["detail"])

            if card["card_mode"] == "rate_change":
                st.success("🔔 Các thông số chi phí dòng tiền của hệ thống đã tự động tái cấu trúc theo lãi suất mới!")

            elif card["card_mode"] == "doodad_expense":
                if card["amount"] >= 0:
                    st.error(f"💸 Đã tự động trừ {card['amount']:,} đ khỏi ví tiền mặt của bạn cho chi phí bất ngờ này.")
                else:
                    st.success(f"🎉 Đã tự động cộng {-card['amount']:,} đ vào ví tiền mặt của bạn!")

            elif card["card_mode"] == "buy_fixed":
                # FIX #5: key theo tên thẻ + lượt chơi để tránh Streamlit giữ lại lựa chọn cũ giữa các thẻ khác nhau
                dec = st.radio("Quyết định đầu tư:", ["Chưa chọn", "Đồng ý đầu tư mua vào", "Bỏ qua cơ hội"],
                                key=f"fixed_dec_{card['name']}_{st.session_state.dice_turns}", horizontal=True)
                if dec == "Đồng ý đầu tư mua vào":
                    st.markdown(f"💵 Vốn mặt cần chi trả ngay: `{card['cost']:,} đ`")
                    if st.session_state.money >= card["cost"]:
                        if st.button("🚀 Ký duyệt hợp đồng", use_container_width=True):
                            st.session_state.money -= card["cost"]
                            st.session_state.asset_list.append({
                                "name": card["name"],
                                "passive": card["passive"],
                                "type": card["asset_cat"],
                                "buy_price": card["cost"],
                                "display_type": card.get("display_type", "Tài sản")
                            })
                            if card.get("debt", 0) > 0:
                                st.session_state.liability_list.append({"name": card["name"], "debt_amount": card["debt"]})
                            st.session_state.current_turn_data = {"type": "Thông báo", "text": f"Giao dịch thành công! Đã sở hữu: {card['name']}"}
                            st.rerun()
                    else:
                        st.error("❌ Tiền mặt trong ví không đủ. Vào mục Tín Dụng vay thêm ngân hàng.")

            elif card["card_mode"] == "variable_market":
                dec = st.radio("Quyết định giao dịch:", ["Chưa chọn", "Đặt lệnh MUA vào", "Đặt lệnh BÁN ra tài sản có sẵn", "Bỏ qua"],
                                key=f"var_dec_{card['name']}_{st.session_state.dice_turns}", horizontal=True)

                if dec == "Đặt lệnh MUA vào":
                    qty = st.number_input("Số lượng mua gom (đơn vị/chỉ):", min_value=1, value=100 if card["asset_cat"] == "cophieu" else 5, step=10)
                    total_pay = qty * card["cost"]
                    st.markdown(f"💰 Tổng tiền thanh toán lệnh mua: `{total_pay:,} đ`")

                    if st.session_state.money >= total_pay:
                        if st.button("🚀 Xác nhận Lệnh mua", use_container_width=True):
                            st.session_state.money -= total_pay

                            found = False
                            for item in st.session_state.asset_list:
                                if item["name"] == card["name"]:
                                    total_old_cost = item["qty"] * item["buy_price"]
                                    total_new_cost = qty * card["cost"]
                                    item["qty"] += qty
                                    item["buy_price"] = int((total_old_cost + total_new_cost) / item["qty"])
                                    item["passive"] += (qty * card["passive_unit"])
                                    found = True
                                    break

                            if not found:
                                st.session_state.asset_list.append({
                                    "name": card["name"],
                                    "qty": qty,
                                    "buy_price": card["cost"],
                                    "passive": qty * card["passive_unit"],
                                    "type": card["asset_cat"],
                                    "display_type": "CHỨNG KHOÁN" if card["asset_cat"] == "cophieu" else "VÀNG CƠ SỞ"
                                })
                            st.session_state.current_turn_data = {"type": "Thông báo Lệnh", "text": f"Đã khớp lệnh MUA thành công {qty} đơn vị {card['name']}"}
                            st.rerun()
                    else:
                        st.error("❌ Lượng tiền mặt không đủ để thanh toán lệnh mua này.")

                elif dec == "Đặt lệnh BÁN ra tài sản có sẵn":
                    user_assets = [i for i in st.session_state.asset_list if i["name"] == card["name"]]
                    if not user_assets:
                        st.warning("⚠️ Bạn hiện tại không sở hữu bất kỳ đơn vị nào của tài sản này để bán chốt lời.")
                    else:
                        asset_item = user_assets[0]
                        st.write(f"Bạn đang có: **{asset_item['qty']}** đơn vị (Giá vốn mua trước đây: {asset_item['buy_price']:,} đ)")
                        qty_sell = st.number_input("Số lượng muốn bán ra:", min_value=1, max_value=asset_item['qty'], value=asset_item['qty'])
                        total_receive = qty_sell * card["cost"]
                        pnl = (card["cost"] - asset_item["buy_price"]) * qty_sell
                        pnl_label = "LÃI" if pnl >= 0 else "LỖ"

                        st.markdown(f"💸 Số tiền thu về ví nếu khớp lệnh bán: **+{total_receive:,} đ** (Lãi/Lỗ so với giá vốn: **{pnl:+,} đ — {pnl_label}**)")
                        if st.button("💰 Xác nhận Khớp lệnh BÁN", use_container_width=True, type="primary"):
                            st.session_state.money += total_receive
                            p_unit = asset_item["passive"] / asset_item["qty"]
                            asset_item["qty"] -= qty_sell
                            asset_item["passive"] = int(asset_item["qty"] * p_unit)

                            if asset_item["qty"] <= 0:
                                st.session_state.asset_list = [i for i in st.session_state.asset_list if i["name"] != card["name"]]

                            st.session_state.current_turn_data = {"type": "Thông báo Lệnh", "text": f"Đã khớp lệnh BÁN thành công {qty_sell} đơn vị {card['name']}"}
                            st.rerun()

            elif card["card_mode"] == "market_crash_boom":
                target_assets = [i for i in st.session_state.asset_list if i["type"] == card["target_cat"]]
                if not target_assets:
                    st.caption("Hiện tại danh mục đầu tư của bạn không giữ loại tài sản thuộc làn sóng biến động này.")
                else:
                    action_label = "cắt lỗ" if card.get("is_crash") else "chốt lời"
                    st.write(f"Các tài sản trong danh mục đủ điều kiện {action_label} theo làn sóng biến động này:")
                    for item in target_assets:
                        if 'qty' in item:
                            current_val = item["qty"] * item["buy_price"]
                        else:
                            current_val = item["buy_price"]

                        final_payout = int(current_val * card["factor"])
                        pnl = final_payout - current_val
                        pnl_color = "#16a34a" if pnl >= 0 else "#dc2626"
                        st.markdown(f"📍 **{item['name']}** -> Giá vốn: {current_val:,} đ | Giá thanh lý hôm nay: **{final_payout:,} đ** | <span style='color:{pnl_color};'>Lãi/Lỗ: {pnl:+,} đ</span>", unsafe_allow_html=True)

                        btn_label = f"🔻 Cắt lỗ ngay: {item['name']}" if card.get("is_crash") else f"💵 Bán chốt lời liền tay: {item['name']}"
                        if st.button(btn_label, key=f"sell_{item['name']}_{st.session_state.dice_turns}"):
                            st.session_state.money += final_payout
                            st.session_state.asset_list = [i for i in st.session_state.asset_list if i["name"] != item["name"]]
                            st.session_state.liability_list = [l for l in st.session_state.liability_list if l["name"] != item["name"]]
                            st.session_state.current_turn_data = {"type": "Thông báo thị trường", "text": f"Bạn đã {action_label} thành công {item['name']}, thu về {final_payout:,} đ tiền mặt."}
                            st.rerun()
        else:
            st.write(turn.get("text", ""))

    with tab_bank_desk:
        st.markdown("##### 🏦 HỆ THỐNG QUẢN LÝ TÍN DỤNG DOANH NGHIỆP & CÁ NHÂN")
        st.warning(f"⚠️ CHÚ Ý: Lãi suất thấu chi tín dụng hiện tại là {(st.session_state.rate_credit*100):.2f}%/tháng. Các khoản vay này sẽ chịu tác động tăng giảm lập tức nếu thị trường vĩ mô biến động.")

        # FIX #5: giới hạn hạn mức vay theo năng lực trả nợ (debt-to-income) — không cho vay vô hạn
        max_credit_limit = max(int(total_income * 6) - st.session_state.bank_loan_manual, 0)
        st.caption(f"📐 Hạn mức tín dụng còn lại theo năng lực trả nợ (≈6 lần tổng thu nhập/tháng): **{max_credit_limit:,} đ**")

        col_v, col_t = st.columns(2)

        with col_v:
            l_input = st.number_input("Điền số tiền muốn vay thêm (đ):", min_value=0, value=0, step=50000000, key="desk_loan_input")
            if l_input > 0 and st.button("💸 Phê duyệt giải ngân lập tức", use_container_width=True):
                if l_input <= max_credit_limit:
                    st.session_state.money += l_input
                    st.session_state.bank_loan_manual += l_input
                    st.rerun()
                else:
                    st.error(f"❌ Ngân hàng từ chối giải ngân: khoản vay vượt quá hạn mức tín dụng cho phép ({max_credit_limit:,} đ) dựa trên thu nhập hiện tại của bạn.")

        with col_t:
            p_input = st.number_input("Điền số tiền muốn hoàn trả nợ gốc (đ):", min_value=0, value=0, step=50000000, key="desk_pay_input")
            if p_input > 0 and st.button("🏦 Xác nhận hoàn trả nợ", use_container_width=True):
                if st.session_state.money >= p_input and p_input <= st.session_state.bank_loan_manual:
                    st.session_state.money -= p_input
                    st.session_state.bank_loan_manual -= p_input
                    st.rerun()
                else:
                    st.error("Số dư ví mặt không đủ hoặc số tiền bạn nhập vượt quá hạn mức dư nợ hiện tại.")

# =========================================================
# 🤖 Ô AI CỐ VẤN TÀI CHÍNH (dạng cửa sổ trượt ra/vào bằng mũi tên)
# Phân tích dòng tiền, tiền mặt, chính sách vay, tâm lý thị trường
# và đưa gợi ý tổng quan + phân tích mua/vay cho từng cơ hội cụ thể.
# =========================================================
def generate_strategic_overview():
    """Tổng quan sức khỏe tài chính sau lượt hiện tại + kết luận hướng đi tiếp theo."""
    tips = []

    if st.session_state.is_bankrupt:
        tips.append(("error", "💀 Bạn đã vỡ nợ. Đây là bài học về việc vay quá khả năng chi trả."))
        return tips, "🎯 Khởi động lại vòng chơi mới và lần này giữ quỹ dự phòng tối thiểu 3-6 tháng chi phí trước khi xuống tiền đầu tư lớn."

    if st.session_state.money < 0:
        tips.append(("error", f"🚨 Ví đang âm {abs(st.session_state.money):,} đ ({st.session_state.bankruptcy_warning}/3 lượt trước khi vỡ nợ)."))
    elif cashflow < 0:
        tips.append(("warning", f"⚠️ Dòng tiền tháng đang ÂM {abs(cashflow):,} đ — đang 'ăn vào' tiền mặt dự trữ dần."))
    else:
        tips.append(("success", f"✅ Dòng tiền đang dương {cashflow:,} đ/tháng."))

    months_reserve = None
    if total_expenses > 0 and st.session_state.money >= 0:
        months_reserve = st.session_state.money / total_expenses
        if months_reserve < 1:
            tips.append(("warning", f"🛟 Quỹ dự phòng khá mỏng: chỉ đủ ~{months_reserve:.1f} tháng chi phí (khuyến nghị 3-6 tháng)."))
        elif months_reserve >= 6:
            tips.append(("info", f"💡 Đang giữ khá nhiều tiền mặt nhàn rỗi (~{months_reserve:.1f} tháng chi phí). Có thể cân nhắc giải ngân một phần."))

    dsr = None
    monthly_debt_service = interest_expense_bank + total_housing_expense
    if total_income > 0:
        dsr = monthly_debt_service / total_income
        if dsr > 0.5:
            tips.append(("warning", f"📐 Tỷ lệ trả nợ/thu nhập (DSR) đang ở mức {dsr*100:.0f}% (khuyến nghị dưới 40-50%)."))

    if st.session_state.market_sentiment == "bear":
        tips.append(("info", "🌡️ Thị trường đang suy thoái (Bear) — lãi vay cao, giá tài sản có xu hướng giảm. Nên phòng thủ, giảm đòn bẩy."))
    elif st.session_state.market_sentiment == "bull":
        tips.append(("info", "🌡️ Thị trường đang hưng phấn (Bull) — chi phí vốn rẻ, thuận lợi giải ngân nhưng cẩn trọng đòn bẩy quá tay."))

    hist = st.session_state.net_worth_history
    if len(hist) >= 2:
        delta = hist[-1] - hist[-2]
        if delta < 0:
            tips.append(("warning", f"📉 Net Worth vừa giảm {abs(delta):,} đ so với lượt trước."))
        else:
            tips.append(("success", f"📈 Net Worth vừa tăng {delta:,} đ so với lượt trước."))

    # ---- Kết luận hướng đi tiếp theo ----
    if st.session_state.money < 0 or (dsr is not None and dsr > 0.6):
        direction = "🎯 Ưu tiên hàng đầu: đưa ví về dương và giảm tỷ lệ nợ/thu nhập trước khi tính đến bất kỳ khoản đầu tư mới nào."
    elif months_reserve is not None and months_reserve < 3:
        direction = "🎯 Nên tích lũy thêm quỹ dự phòng (tối thiểu 3 tháng chi phí) trước khi mở rộng đòn bẩy mới."
    elif total_expenses > 0 and total_passive_income >= total_expenses:
        direction = "🎯 Bạn đã đạt tự do tài chính cơ bản (thu nhập thụ động ≥ chi phí)! Có thể cân nhắc đa dạng hoá danh mục hoặc giảm rủi ro tập trung."
    elif total_expenses > 0 and total_passive_income < total_expenses * 0.5:
        direction = "🎯 Nên tập trung xây dựng thêm tài sản tạo dòng tiền thụ động (BĐS cho thuê, cổ tức) để tiến gần mục tiêu tự do tài chính hơn."
    else:
        direction = "🎯 Đang đi đúng hướng — tiếp tục tích luỹ tài sản dòng tiền dương, giữ kỷ luật vay nợ và theo dõi biến động lãi suất."

    return tips, direction


def generate_opportunity_verdict():
    """Phân tích chuyên sâu lá bài cơ hội đang hiện ra: NÊN MUA hay KHÔNG, và đặc biệt CÓ NÊN VAY hay không."""
    turn = st.session_state.current_turn_data
    if "card" not in turn:
        return None
    card = turn["card"]
    mode = card.get("card_mode")

    if mode == "buy_fixed" and card.get("cost", 0) > 0:
        cost = card["cost"]
        debt = card.get("debt", 0)
        annual_yield = (card.get("passive", 0) * 12 / cost) * 100 if cost else 0
        reasons = []
        cash_after = st.session_state.money - cost
        reserve_after = cash_after / total_expenses if total_expenses > 0 else None
        monthly_debt_service_now = interest_expense_bank + total_housing_expense

        if debt > 0:
            cost_of_capital = st.session_state.rate_mortgage * 12 * 100
            spread = annual_yield - cost_of_capital
            reasons.append(f"Lợi suất cho thuê ròng ước tính: **{annual_yield:.1f}%/năm**")
            reasons.append(f"Lãi vay thế chấp hiện tại: **{cost_of_capital:.1f}%/năm**")
            reasons.append(f"Chênh lệch đòn bẩy (spread): **{spread:+.1f} điểm %** {'(có lợi)' if spread > 0 else '(bất lợi)'}")

            new_debt_service = debt * (st.session_state.rate_mortgage + 0.005)
            projected_income = total_income + card.get("passive", 0)
            projected_dsr = (monthly_debt_service_now + new_debt_service) / projected_income if projected_income > 0 else 1
            reasons.append(f"📐 DSR dự kiến SAU khi vay mua: **{projected_dsr*100:.0f}%** (hiện tại: {(monthly_debt_service_now/total_income*100 if total_income>0 else 0):.0f}%)")

            if reserve_after is not None and reserve_after < 1:
                verdict, level = "❌ KHÔNG NÊN MUA", "error"
                reasons.append(f"Sau khi mua, quỹ dự phòng chỉ còn ~{reserve_after:.1f} tháng chi phí — quá mỏng, rủi ro cao nếu có biến cố bất ngờ.")
            elif projected_dsr > 0.55:
                verdict, level = "⚠️ KHÔNG NÊN VAY LÚC NÀY (RỦI RO ĐÒN BẨY CAO)", "warning"
                reasons.append("Nếu nhận khoản vay thế chấp đi kèm, tỷ lệ trả nợ/thu nhập sẽ vượt ngưỡng an toàn 50-55%. Nên chờ thu nhập/dòng tiền cải thiện trước.")
            elif spread <= 0:
                verdict, level = "❌ KHÔNG NÊN VAY MUA", "error"
                reasons.append("Lãi vay thế chấp cao hơn lợi suất cho thuê ròng — dùng đòn bẩy ở đây đang bất lợi, dòng tiền có thể âm sau khi trả nợ.")
            else:
                verdict, level = "✅ NÊN MUA — ĐÒN BẨY ĐANG CÓ LỢI", "success"
                reasons.append("Lợi suất cao hơn lãi vay và quỹ dự phòng vẫn an toàn sau khi mua — đây là kiểu đòn bẩy 'tài sản tự trả nợ' đúng nghĩa.")
        else:
            reasons.append(f"Lợi suất ước tính: **{annual_yield:.1f}%/năm**, không cần vay (mua bằng tiền mặt).")
            if reserve_after is not None and reserve_after < 1:
                verdict, level = "⚠️ CÂN NHẮC (quỹ dự phòng sẽ cạn)", "warning"
                reasons.append(f"Sau khi mua, quỹ dự phòng chỉ còn ~{reserve_after:.1f} tháng chi phí.")
            elif annual_yield >= 7:
                verdict, level = "✅ NÊN MUA (lợi suất tốt hơn gửi tiết kiệm)", "success"
            else:
                verdict, level = "🤔 CÂN NHẮC (lợi suất chưa thực sự nổi bật)", "info"

        if st.session_state.money < cost:
            reasons.append("⚠️ Tiền mặt hiện tại KHÔNG đủ để mua nếu không vay thêm tín dụng ngắn hạn — điều này sẽ cộng dồn một khoản vay lãi suất cao khác, làm DSR xấu hơn nữa.")

        return {"title": card["name"], "verdict": verdict, "level": level, "reasons": reasons}

    elif mode == "variable_market":
        reasons = []
        if st.session_state.market_sentiment == "bear":
            verdict, level = "✅ ĐIỂM GIẢI NGÂN TỐT (giá đang thấp)", "success"
            reasons.append("Thị trường đang bi quan (Bear) — giá đang ở vùng thấp trong chu kỳ, phù hợp để mua tích lũy (DCA) nếu có dòng tiền nhàn rỗi. Tránh dồn hết vốn một lần.")
        elif st.session_state.market_sentiment == "bull":
            verdict, level = "⚠️ THẬN TRỌNG (giá đang cao)", "warning"
            reasons.append("Thị trường đang hưng phấn (Bull) — giá đang ở vùng cao, rủi ro mua đuổi ở đỉnh chu kỳ.")
        else:
            verdict, level = "🤔 TRUNG TÍNH", "info"
            reasons.append("Thị trường chưa có tín hiệu tăng/giảm rõ ràng — nên theo chiến lược dài hạn thay vì đoán đỉnh/đáy.")

        reasons.append("⚠️ KHÔNG nên vay tín dụng lãi suất cao để mua cổ phiếu/tài sản biến động mạnh — rủi ro kép nếu giá giảm trong khi vẫn phải trả lãi vay cố định hàng tháng.")
        if total_expenses > 0:
            reserve_months = st.session_state.money / total_expenses
            if reserve_months < 2:
                reasons.append(f"Quỹ dự phòng hiện chỉ ~{reserve_months:.1f} tháng chi phí — nên ưu tiên giữ tiền mặt hơn là giải ngân thêm lúc này.")
        return {"title": card["name"], "verdict": verdict, "level": level, "reasons": reasons}

    return None


with col_ai:
    arrow_label = "◀ ĐÓNG" if st.session_state.ai_panel_open else "🤖 ▶"
    if st.button(arrow_label, key="ai_toggle_btn", use_container_width=True, type="primary" if not st.session_state.ai_panel_open else "secondary"):
        st.session_state.ai_panel_open = not st.session_state.ai_panel_open
        st.rerun()

    if st.session_state.ai_panel_open:
        st.markdown("### 🤖 AI CỐ VẤN TÀI CHÍNH")
        st.caption("Phân tích tự động theo dòng tiền, tiền mặt, lãi suất & tâm lý thị trường hiện tại — bạn vẫn là người ra quyết định cuối cùng.")

        st.markdown(f"#### 🧭 TỔNG QUAN SAU LƯỢT #{st.session_state.dice_turns}")
        overview_tips, direction = generate_strategic_overview()
        level_fn_map = {"error": st.error, "warning": st.warning, "success": st.success, "info": st.info}
        for level, text in overview_tips:
            level_fn_map.get(level, st.info)(text)
        st.markdown(f"<div class='ai-tip-box'><b>HƯỚNG ĐI TIẾP THEO:</b><br>{direction}</div>", unsafe_allow_html=True)

        opp = generate_opportunity_verdict()
        if opp:
            st.markdown(f"#### 🎯 PHÂN TÍCH CƠ HỘI: {opp['title']}")
            level_fn_map.get(opp["level"], st.info)(f"**{opp['verdict']}**")
            for r in opp["reasons"]:
                st.markdown(f"- {r}")
        else:
            st.caption("Chưa có cơ hội đầu tư (BĐS/cổ phiếu) nào đang hiện ra ở lượt này để phân tích.")

        with st.expander("📚 Nguyên tắc AI đang dùng để tư vấn"):
            st.markdown("""
- **Khủng hoảng tiền mặt** luôn được ưu tiên cảnh báo trước tiên.
- **Quỹ dự phòng**: khuyến nghị giữ 3-6 tháng chi phí bằng tiền mặt.
- **DSR (Debt Service Ratio)**: tỷ lệ trả nợ/thu nhập trên 50-55% được coi là rủi ro cao.
- **Chênh lệch đòn bẩy (spread)**: so sánh lợi suất tài sản với lãi vay để quyết định có nên vay không.
- **Tâm lý thị trường (Bull/Bear)** ảnh hưởng đến gợi ý thời điểm mua/bán.
- **Xu hướng Net Worth** giữa các lượt để đánh giá bạn đang giàu lên hay nghèo đi thực sự.
            """)
    else:
        st.markdown(
            "<div style='writing-mode: vertical-rl; text-orientation: mixed; text-align:center; "
            "color:#7c3aed; font-weight:700; font-size:13px; margin-top:30px; letter-spacing:1px;'>"
            "🤖 AI CỐ VẤN — bấm mũi tên để mở</div>",
            unsafe_allow_html=True
        )
