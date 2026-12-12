import streamlit as st
import sqlite3
from database import save_message, get_chat_history 

# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="Smart Shop AI",
    page_icon="🛍️",
    layout="wide"
)

# ---------------- CUSTOM CSS ----------------

st.markdown("""
<style>

.stApp {
    background: #F5F7FC;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

/* SIDEBAR */

[data-testid="stSidebar"] {
    background: linear-gradient(160deg, #E9EDFF, #F8F9FF 65%, #EEF3FF);
    border-right: 1px solid #DDE4F5;
}

[data-testid="stSidebar"] > div:first-child {
    padding-top: 8px !important;
    padding-left: 18px;
    padding-right: 18px;
}

/* BRAND CARD */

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

/* NAVIGATION */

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
    transition: all .2s ease;
}

[data-testid="stSidebar"] button[kind="secondary"] {
    background: rgba(255,255,255,.85);
    color: #405477;
    border: 1px solid #E1E6F2;
}

[data-testid="stSidebar"] button[kind="secondary"]:hover {
    background: #E1E9FF;
    border-color: #8295CF;
    transform: translateX(4px);
}

[data-testid="stSidebar"] button[kind="primary"] {
    background: linear-gradient(110deg, #354B85, #6579C4);
    color: white;
    border: none;
    box-shadow: 0 5px 13px rgba(53,75,133,.20);
}

/* SYSTEM STATUS */

.sidebar-footer {
    background: white;
    padding: 17px;
    border-radius: 16px;
    border: 1px solid #E1E7F3;
    margin-top: 35px;
    color: #53617E;
    font-size: 12px;
    box-shadow: 0 4px 14px rgba(40,60,100,.05);
}

/* COLLAPSE BUTTON */

[data-testid="stSidebarHeader"] button {
    background: white !important;
    border: 1px solid #D5DDF0 !important;
    border-radius: 12px !important;
    width: 42px !important;
    height: 42px !important;
    color: #405A96 !important;
    box-shadow: 0 4px 12px rgba(53,75,133,.15);
}

/* HERO */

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
    font-weight: 600;
    letter-spacing: 1px;
    margin-bottom: 16px;
}

.hero h1 {
    color: white;
    font-size: 36px;
    font-weight: 750;
    margin-bottom: 12px;
}

.hero-description {
    color: #E1E8FA;
    font-size: 15px;
    line-height: 1.8;
    margin-bottom: 8px;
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

/* METRIC CARDS */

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

conn = sqlite3.connect("data/shop.db")

products = conn.execute("""
    SELECT product_name, category, quantity, price, rack_location
    FROM products
    ORDER BY product_name
""").fetchall()

conn.close()


# ---------------- DASHBOARD DATA ----------------

total_products = len(products)
total_stock = sum(p[2] for p in products)
low_stock = sum(1 for p in products if p[2] <= 5)
categories = len(set(p[1] for p in products))


# ---------------- SIDEBAR ----------------

if "page" not in st.session_state:
    st.session_state.page = "Dashboard"

with st.sidebar:

    st.markdown("""
    <div class="brand-box">
        <div style="font-size:34px;">🛍️</div>
        <div class="brand-title">Smart Shop AI</div>
        <div class="brand-subtitle">
            Your Intelligent Retail Partner
        </div>
    </div>

    <div class="nav-heading">✦ WORKSPACE</div>
    """, unsafe_allow_html=True)

    pages = [
        ("Dashboard", "📊"),
        ("Inventory", "📦"),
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
        <div style="color:#239B72;font-weight:750;">
            ● SYSTEM ONLINE
        </div>
        <div style="margin-top:10px;font-weight:650;">
            Smart Shop AI <span style="color:#8995AE;">v1.0</span>
        </div>
        <div style="margin-top:7px;color:#8995AE;">
            Powered by Intelligent Technology
        </div>
    </div>
    """, unsafe_allow_html=True)
page = st.session_state.page

# Update URL based on selected page
page_urls = {
    "Dashboard": "",
    "Inventory": "inventory",
    "AI Assistant": "ai-assistant",
    "Notifications": "notifications"
}

st.query_params["page"] = page_urls[page]


# ==================================================
# DASHBOARD PAGE
# ==================================================

if page == "Dashboard":

    st.html("""
    <div class="hero">
        <div class="hero-tag">✨ SMART RETAIL MANAGEMENT</div>

        <h1>Welcome to Smart Shop AI 👋</h1>

        <p class="hero-description">
            Your shop, smarter than ever!
        </p>

        <p class="hero-description">
            Manage your inventory, track products and assist
            customers with intelligent AI technology.
        </p>

        <p class="hero-description">
            Everything you need to run your shop
            <span class="hero-highlight">
                smarter, faster and easier.
            </span>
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

    for col, (icon, label, value) in zip(
        [c1, c2, c3, c4], metrics
    ):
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
            st.dataframe(
                [
                    {
                        "Product": p[0],
                        "Category": p[1],
                        "Stock": p[2],
                        "Price (₹)": p[3],
                        "Location": p[4]
                    }
                    for p in products
                ],
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No products available.")

    with right:

        st.markdown("#### 📊 Category Distribution")

        category_counts = {}

        for p in products:
            category_counts[p[1]] = (
                category_counts.get(p[1], 0) + 1
            )

        if category_counts:
            st.bar_chart(category_counts)

        st.markdown("#### ⚡ Stock Alerts")

        alerts = [p for p in products if p[2] <= 5]

        if alerts:
            for p in alerts:
                st.warning(f"{p[0]} — Only {p[2]} left")
        else:
            st.success("All products have sufficient stock!")

    st.divider()
    st.caption("Smart Shop AI • Intelligent Retail Experience")


# ==================================================
# INVENTORY PAGE
# ==================================================

elif page == "Inventory":

    st.title("📦 Inventory Management")
    st.write("Manage and monitor all your shop products.")

    if products:

        st.metric("Total Products", total_products)

        st.dataframe(
            [
                {
                    "Product": p[0],
                    "Category": p[1],
                    "Quantity": p[2],
                    "Price (₹)": p[3],
                    "Rack Location": p[4]
                }
                for p in products
            ],
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No products found.")



# ==================================================
# AI ASSISTANT PAGE
# ==================================================

elif page == "AI Assistant":

    from agent import agent

    st.title("🤖 AI Shopping Assistant")
    st.write("Ask me anything about products in our shop!")

    st.markdown("### 💬 Chat with Smart Shop Agent")

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    # Display previous chat messages
    for chat in st.session_state.chat_history:

        with st.chat_message(chat["role"]):
            st.write(chat["message"])

    # Customer input
    user_query = st.chat_input(
        "Ask about a product... e.g. Necklace"
    )

 
    if user_query:

        # Show customer message immediately
        with st.chat_message("user"):
            st.write(user_query)

        # Save customer message
        st.session_state.chat_history.append({
            "role": "user",
            "message": user_query
        })

        # Show AI thinking status
        with st.chat_message("assistant"):

            with st.status("🤖 Thinking...", expanded=True) as status:

                st.write("Understanding your request...")
                result = agent.process_request(user_query)

                status.update(
                    label="✨ Preparing your answer...",
                    state="complete",
                    expanded=False
                )

            response = result["message"]
            st.write(response)

        # Save AI response
        st.session_state.chat_history.append({
            "role": "assistant",
            "message": response
        })

        st.rerun()

    # Clear Chat
    if st.button("Clear Chat"):
        st.session_state.chat_history = []
        st.rerun()

# ==================================================
# NOTIFICATIONS PAGE
# ==================================================

elif page == "Notifications":

    st.title("🔔 Notifications")

    st.write(
        "Customer help requests and shop alerts will appear here."
    )

    st.info(
        "Notification functionality will be added in the next step."
    )
