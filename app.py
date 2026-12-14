import altair as alt
import streamlit as st
import sqlite3
import pandas as pd
from database import (
    save_message,
    get_chat_history,
    record_sale,
    register_user,
    login_user
)
from rag_engine import ask_rag

# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="Smart Shop AI",
    page_icon="🛍️",
    layout="wide"
)

# ---------------- AUTHENTICATION ----------------

if "user_id" not in st.session_state:
    st.session_state.user_id = None

if "auth_page" not in st.session_state:
    st.session_state.auth_page = "register"

if st.session_state.user_id is None:

    st.markdown("""
        <style>
        .auth-title {
            text-align: center;
            font-size: 32px;
            font-weight: 700;
            margin-top: 40px;
        }
        .auth-subtitle {
            text-align: center;
            color: gray;
            margin-bottom: 30px;
        }
        </style>
    """, unsafe_allow_html=True)

    st.markdown(
        '<div class="auth-title">🛍️ Smart Shop AI</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="auth-subtitle">Your intelligent shopping assistant</div>',
        unsafe_allow_html=True
    )

    _, center, _ = st.columns([1, 1.2, 1])

    with center:

        if st.session_state.auth_page == "register":

            st.subheader("Create your account")
            st.caption("Join Smart Shop AI and manage your shop smarter.")

            username = st.text_input("Username")
            email = st.text_input("Email address")
            password = st.text_input("Password", type="password")

            if st.button("Create Account", use_container_width=True):
                if username.strip() and email.strip() and password:
                    success, message = register_user(
                        username, email, password
                    )

                    if success:
                        st.success(message)
                    else:
                        st.error(message)
                else:
                    st.warning("Please fill all fields!")

            st.write("Already have an account?")

            if st.button("Login", use_container_width=True):
                st.session_state.auth_page = "login"
                st.rerun()

        else:

            st.subheader("Welcome Back!")
            st.caption("Login to continue to your dashboard.")

            email = st.text_input("Email address")
            password = st.text_input("Password", type="password")

            if st.button("Login", use_container_width=True):
                if email.strip() and password:
                    user_id = login_user(email, password)

                    if user_id:
                        st.session_state.user_id = user_id
                        st.session_state.username = email
                        st.rerun()
                    else:
                        st.error("Invalid email or password!")
                else:
                    st.warning("Please enter email and password.")

            st.write("Don't have an account?")

            if st.button("Create Account", use_container_width=True):
                st.session_state.auth_page = "register"
                st.rerun()

    st.stop()

# ---------------- CUSTOM CSS ----------------

st.markdown("""
<style>
.stApp { background: #F5F7FC; }

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

[data-testid="stSidebar"] {
    background: linear-gradient(160deg, #E9EDFF, #F8F9FF 65%, #EEF3FF);
    border-right: 1px solid #DDE4F5;
}

[data-testid="stSidebar"] > div:first-child {
    padding-top: 8px !important;
    padding-left: 18px;
    padding-right: 18px;
}

.brand-box {
    background: linear-gradient(135deg, #263D70, #526CB5, #788BD0);
    padding: 25px 18px;
    border-radius: 20px;
    margin: 12px 0 30px;
    box-shadow: 0 10px 25px rgba(48,68,125,.20);
}

.brand-title {
    font-size: 23px;
    font-weight: 800;
    color: white;
    margin-top: 8px;
}

.brand-subtitle {
    color: #E5EAFF;
    font-size: 12px;
    margin-top: 7px;
}

.nav-heading {
    color: #7C89AA;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 2px;
    margin: 22px 0 13px 8px;
}

[data-testid="stSidebar"] [data-testid="stButton"] {
    margin-bottom: 8px;
}

[data-testid="stSidebar"] [data-testid="stButton"] button {
    min-height: 50px;
    border-radius: 13px;
    text-align: left;
    font-size: 14px;
    font-weight: 650;
    padding: 10px 15px;
}

[data-testid="stSidebar"] button[kind="secondary"] {
    background: rgba(255,255,255,.85);
    color: #405477;
    border: 1px solid #E1E6F2;
}

[data-testid="stSidebar"] button[kind="primary"] {
    background: linear-gradient(110deg, #354B85, #6579C4);
    color: white;
    border: none;
}

.sidebar-footer {
    background: white;
    padding: 17px;
    border-radius: 16px;
    border: 1px solid #E1E7F3;
    margin-top: 35px;
    color: #53617E;
    font-size: 12px;
}

.hero {
    background: linear-gradient(115deg, #243B67, #5269A9 65%, #7186C9);
    padding: 38px 40px;
    border-radius: 20px;
    color: white;
    margin-bottom: 30px;
    box-shadow: 0 10px 25px rgba(36,59,103,.13);
}

.hero-tag {
    display: inline-block;
    background: rgba(255,255,255,.16);
    color: #EAF0FF;
    padding: 7px 14px;
    border-radius: 20px;
    font-size: 12px;
    margin-bottom: 16px;
}

.hero h1 {
    color: white;
    font-size: 36px;
    font-weight: 750;
}

.hero-description {
    color: #E1E8FA;
    font-size: 15px;
    line-height: 1.8;
}

.hero-highlight {
    color: white;
    font-weight: 700;
}

.hero-bottom {
    margin-top: 22px;
    padding-top: 16px;
    border-top: 1px solid rgba(255,255,255,.2);
    color: #E5EBFF;
    font-size: 13px;
}

.metric-card {
    background: white;
    padding: 22px;
    border-radius: 15px;
    border: 1px solid #E8ECF5;
    box-shadow: 0 4px 15px rgba(30,50,90,.04);
    min-height: 140px;
}

.metric-label {
    color: #718096;
    font-size: 14px;
}

.metric-value {
    color: #253858;
    font-size: 30px;
    font-weight: 700;
    margin-top: 8px;
}

.section-title {
    color: #263858;
    font-size: 21px;
    font-weight: 700;
    margin-top: 25px;
    margin-bottom: 12px;
}
</style>
""", unsafe_allow_html=True)


# ---------------- DATABASE ----------------

def get_products():
    conn = sqlite3.connect("data/shop.db")
    data = conn.execute("""
        SELECT id, product_name, category, quantity, price, rack_location
        FROM products
        ORDER BY product_name
    """).fetchall()
    conn.close()
    return data


products = get_products()

total_products = len(products)
total_stock = sum(p[3] for p in products)
low_stock = sum(1 for p in products if p[3] <= 5)
categories = len(set(p[2] for p in products))


# ---------------- SIDEBAR ----------------

if "page" not in st.session_state:
    st.session_state.page = "Dashboard"

with st.sidebar:

    st.markdown("""
    <div class="brand-box">
        <div style="font-size:34px;">🛍️</div>
        <div class="brand-title">Smart Shop AI</div>
        <div class="brand-subtitle">Your Intelligent Retail Partner</div>
    </div>
    <div class="nav-heading">✦ WORKSPACE</div>
    """, unsafe_allow_html=True)

    pages = [
        ("Dashboard", "📊"),
        ("Inventory", "📦"),
        ("Sales", "💰"),
        ("AI Assistant", "🤖"),
        ("Notifications", "🔔")
    ]

    for name, icon in pages:
        selected = st.session_state.page == name

        if st.button(
            f"{'●' if selected else '○'}   {icon}   {name}",
            key=f"nav_{name}",
            use_container_width=True,
            type="primary" if selected else "secondary"
        ):
            st.session_state.page = name
            st.rerun()

    st.markdown("""
    <div class="nav-heading">✦ SYSTEM STATUS</div>
    <div class="sidebar-footer">
        <div style="color:#239B72;font-weight:750;">● SYSTEM ONLINE</div>
        <div style="margin-top:10px;font-weight:650;">
            Smart Shop AI <span style="color:#8995AE;">v1.0</span>
        </div>
        <div style="margin-top:7px;color:#8995AE;">
            Powered by Intelligent Technology
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    st.write(f"👤 {st.session_state.username}")

    if st.button("🚪 Logout", use_container_width=True):

        st.session_state.user_id = None
        st.session_state.username = None
        st.session_state.chat_history = []
        st.session_state.loaded_chat_user_id = None
        st.session_state.auth_page = "login"

        st.rerun()

page = st.session_state.page

page_urls = {
    "Dashboard": "",
    "Inventory": "inventory",
    "Sales": "sales",
    "AI Assistant": "ai-assistant",
    "Notifications": "notifications"
}

st.query_params["page"] = page_urls[page]


# ==================================================
# DASHBOARD
# ==================================================

if page == "Dashboard":

    st.html("""
    <div class="hero">
        <div class="hero-tag">✨ SMART RETAIL MANAGEMENT</div>
        <h1>Welcome to Smart Shop AI 👋</h1>
        <p class="hero-description">Your shop, smarter than ever!</p>
        <p class="hero-description">
            Manage your inventory, track products and assist
            customers with intelligent AI technology.
        </p>
        <p class="hero-description">
            Everything you need to run your shop
            <span class="hero-highlight">smarter, faster and easier.</span>
        </p>
        <div class="hero-bottom">
            🛍️ Smart Shopping &nbsp; • &nbsp;
            📦 Inventory Management &nbsp; • &nbsp;
            🤖 AI Assistance
        </div>
    </div>
    """)

    st.markdown(
        '<div class="section-title">Store Overview</div>',
        unsafe_allow_html=True
    )

    c1, c2, c3, c4 = st.columns(4)

    metrics = [
        ("📦", "Total Products", total_products),
        ("🛒", "Total Stock Units", total_stock),
        ("⚠️", "Low Stock Items", low_stock),
        ("🏷️", "Categories", categories)
    ]

    for col, (icon, label, value) in zip([c1, c2, c3, c4], metrics):
        with col:
            st.markdown(f"""
            <div class="metric-card">
                <div style="font-size:25px">{icon}</div>
                <div class="metric-label">{label}</div>
                <div class="metric-value">{value}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown(
        '<div class="section-title">Inventory Snapshot</div>',
        unsafe_allow_html=True
    )

    left, right = st.columns([1.4, 1])

    with left:
        st.markdown("#### 📋 Product Overview")

        if products:
            st.dataframe([
                {
                    "Product": p[1],
                    "Category": p[2],
                    "Stock": p[3],
                    "Price (₹)": p[4],
                    "Location": p[5]
                }
                for p in products
            ], use_container_width=True, hide_index=True)
        else:
            st.info("No products available.")

    with right:
        st.markdown("#### 📊 Category Distribution")

        category_counts = {}
        for p in products:
            category_counts[p[2]] = category_counts.get(p[2], 0) + 1

        if category_counts:
            st.bar_chart(category_counts)

        st.markdown("#### ⚡ Stock Alerts")

        alerts = [p for p in products if p[3] <= 5]

        if alerts:
            for p in alerts:
                st.warning(f"{p[1]} — Only {p[3]} left")
        else:
            st.success("All products have sufficient stock!")

    st.divider()
    st.caption("Smart Shop AI • Intelligent Retail Experience")


# ==================================================
# INVENTORY
# ==================================================

elif page == "Inventory":

    st.title("📦 Inventory Management")
    st.write("Manage and monitor all your shop products.")

    if products:
        st.metric("Total Products", total_products)

        st.dataframe([
            {
                "Product": p[1],
                "Category": p[2],
                "Quantity": p[3],
                "Price (₹)": p[4],
                "Rack Location": p[5]
            }
            for p in products
        ], use_container_width=True, hide_index=True)
    else:
        st.info("No products found.")


# ==================================================
# SALES
# ==================================================

elif page == "Sales":

    st.title("💰 Sales Management")
    st.write("Record product sales and monitor your sales history.")

    # SUCCESS MESSAGE
    if "sale_message" in st.session_state:
        st.success(st.session_state.sale_message)
        del st.session_state.sale_message

    st.markdown("### 🛒 Record New Sale")

    available_products = [p for p in products if p[3] > 0]

    if available_products:

        with st.form("sales_form"):

            selected_product = st.selectbox(
                "Select Product",
                available_products,
                format_func=lambda p: (
                    f"{p[1]} — Stock: {p[3]} — ₹{p[4]}"
                )
            )

            quantity_sold = st.number_input(
                "Quantity Sold",
                min_value=1,
                max_value=selected_product[3],
                step=1
            )

            submitted = st.form_submit_button(
                "💰 Record Sale",
                use_container_width=True
            )

            if submitted:
                success = record_sale(
                    selected_product[0],
                    int(quantity_sold)
                )

                if success:
                    st.session_state.sale_message = (
                        f"{selected_product[1]} sale recorded successfully!"
                    )
                    st.rerun()
                else:
                    st.error("Sale failed. Please check available stock.")

    else:
        st.info("No products available for sale.")

    # SALES HISTORY

    st.divider()
    st.subheader("📊 Recent Sales")

    conn = sqlite3.connect("data/shop.db")

    sales = conn.execute("""
        SELECT p.product_name, s.quantity_sold, DATE(s.sale_date)
        FROM sales s
        JOIN products p ON s.product_id = p.id
        ORDER BY s.id DESC
    """).fetchall()

    conn.close()

    if sales:
        st.dataframe([
            {
                "Product": s[0],
                "Quantity Sold": s[1],
                "Sale Date": s[2]
            }
            for s in sales
        ], use_container_width=True, hide_index=True)
    else:
        st.info("No sales recorded yet.")

    # SALES ANALYTICS

    st.divider()
    st.subheader("📈 Sales Analytics")

    conn = sqlite3.connect("data/shop.db")

    analytics = conn.execute("""
        SELECT SUM(quantity_sold), COUNT(*)
        FROM sales
    """).fetchone()

    best_seller = conn.execute("""
        SELECT p.product_name, SUM(s.quantity_sold)
        FROM sales s
        JOIN products p ON p.id = s.product_id
        GROUP BY p.id
        ORDER BY SUM(s.quantity_sold) DESC
        LIMIT 1
    """).fetchone()

    chart_data = conn.execute("""
        SELECT p.product_name, SUM(s.quantity_sold)
        FROM sales s
        JOIN products p ON p.id = s.product_id
        GROUP BY p.id
        ORDER BY SUM(s.quantity_sold) DESC
    """).fetchall()

    conn.close()

    total_sold = analytics[0] or 0
    total_transactions = analytics[1] or 0
    best_product = best_seller[0] if best_seller else "No sales yet"

    col1, col2, col3 = st.columns(3)

    col1.metric("📦 Total Products Sold", total_sold)
    col2.metric("🧾 Total Transactions", total_transactions)
    col3.metric("🏆 Best-Selling Product", best_product)

    if chart_data:
        st.markdown("#### Product-wise Sales")

        chart_df = pd.DataFrame(
            chart_data,
            columns=["Product", "Quantity Sold"]
        )

        chart = alt.Chart(chart_df).mark_bar(
    cornerRadiusTopLeft=6,
    cornerRadiusTopRight=6,
    color="#526CB5"
        ).encode(
            x=alt.X("Product:N", title="Product", sort="-y"),
            y=alt.Y("Quantity Sold:Q", title="Quantity Sold"),
            tooltip=["Product", "Quantity Sold"]
        ).properties(
            height=350
        )

        st.altair_chart(
            chart,
            use_container_width=True,
            theme="streamlit",
            key="sales_chart"
        )
    else:
        st.info("No sales data available yet.")


# ==================================================
# AI ASSISTANT
# ==================================================
elif page == "AI Assistant":

    st.title("🤖 AI Shopping Assistant")

    user_id = st.session_state.user_id

    # Load logged-in user's chat history
    if st.session_state.get("loaded_chat_user_id") != user_id:

        history = get_chat_history(user_id)

        st.session_state.chat_history = [
            {"role": chat[0], "message": chat[1]}
            for chat in history
        ]

        st.session_state.loaded_chat_user_id = user_id

    # Display previous chats
    for chat in st.session_state.chat_history:
        with st.chat_message(chat["role"]):
            st.write(chat["message"])

    # User input
    user_query = st.chat_input("Ask about your shop...")

    if user_query:

        save_message(user_id, "user", user_query)

        st.session_state.chat_history.append({
            "role": "user",
            "message": user_query
        })

        with st.chat_message("user"):
            st.write(user_query)

        with st.chat_message("assistant"):

            response = ask_rag(user_query)

            st.write(response)

        save_message(user_id, "assistant", response)

        st.session_state.chat_history.append({
            "role": "assistant",
            "message": response
        })

        st.rerun()
# ==================================================
# NOTIFICATIONS
# ==================================================

elif page == "Notifications":

    st.title("🔔 Notifications")

    st.write(
        "Customer help requests and shop alerts will appear here."
    )

    st.info(
        "Notification functionality will be added in the next step."
    )
