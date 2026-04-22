import streamlit as st
import pandas as pd
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from datetime import date
import streamlit.components.v1 as components

# ===============================
# Page Config
# ===============================
st.set_page_config(
    page_title="Sales Delivery Automation",
    page_icon="📧",
    layout="wide"
)

# Custom CSS
st.markdown("""
    <style>
    .stButton>button { width: 100%; border-radius: 5px; height: 3em; font-weight: bold; }
    .stMetric { background-color: #ffffff; border: 1px solid #e2e8f0; padding: 10px; border-radius: 10px; }
    </style>
    """, unsafe_allow_html=True)

# ===============================
# Constants & Config
# ===============================
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
SENDER_EMAIL = "moustafaomar.9@gmail.com"
SENDER_PASSWORD = "ttcu tuen egxh fjgm"

ALLOWED_STATUS = ["Delivery", "Embossed", "HC Delivery", "New Cards", "Pending"]
EMAIL_COLUMNS = ["Agent Code", "Name", "Address", "Mobile", "Home Phone", "Delivery Date", "Product Status", "Price", "Courier", "Product Name", "Case Description"]
TEAM_COLORS = {"Team A": "#2563eb", "Team B": "#16a34a", "Team C": "#9333ea", "Team D": "#dc2626"}
DEFAULT_COLOR = "#0f172a"

STATUS_ROW_COLORS = {
    "Delivery": "#dcfce7",
    "HC Delivery": "#dbeafe",
    "Embossed": "#fef9c3",
    "New Cards": "#f3e8ff",
    "Pending Delivery": "#fee2e2"
}

# ===============================
# Email Sender
# ===============================
def send_email(to_email, cc_email, subject, html_body):
    try:
        msg = MIMEMultipart()
        msg["From"] = SENDER_EMAIL
        msg["To"] = str(to_email)
        msg["Subject"] = subject
        if cc_email:
            msg["Cc"] = str(cc_email)
        msg.attach(MIMEText(html_body, "html", "utf-8"))
        recipients = [to_email]
        if cc_email: recipients.append(cc_email)
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            server.send_message(msg, to_addrs=recipients)
        return True
    except Exception as e:
        st.error(f"Error sending to {to_email}: {e}")
        return False

# ===============================
# HTML Builder
# ===============================
def build_html(agent_code, team_name, date_from, date_to, df):
    color = TEAM_COLORS.get(team_name, DEFAULT_COLOR)
    total_rows = len(df)

    re_delivery_count = df["Case Description"].dropna().astype(str).str.strip().ne("").sum()
    first_time_count = total_rows - re_delivery_count

    status_counts = df["Product Status"].value_counts().to_dict()
    delivery_count = status_counts.get("Delivery", 0)
    hc_delivery_count = status_counts.get("HC Delivery", 0)
    embossed_count = status_counts.get("Embossed", 0)
    new_cards_count = status_counts.get("New Cards", 0)
    pending_count = status_counts.get("Pending", 0)

    # 1. Courier Summary Table
    courier_status = df.pivot_table(index="Courier", columns="Product Status", aggfunc="size", fill_value=0)
    courier_status = courier_status.loc[:, courier_status.sum() > 0]
    courier_status["Total"] = courier_status.sum(axis=1)
    courier_status = courier_status[courier_status["Total"] > 0].reset_index()
    courier_status_html = courier_status.to_html(index=False, escape=False) if not courier_status.empty else ""

    # 2. Detailed Table Builder
    rows_html = ""
    df_temp = df.copy()
    if "Delivery Date" in df_temp.columns:
        # تحويل للتاريخ فقط بدون وقت عند العرض
        df_temp["Delivery Date"] = pd.to_datetime(df_temp["Delivery Date"]).dt.strftime('%d/%m/%Y')

    for _, row in df_temp.iterrows():
        st_val = row["Product Status"]
        bg_color = STATUS_ROW_COLORS.get(st_val, "#ffffff")
        status_map = {"Delivery": "🚚 Delivery", "Embossed": "💳 Embossed", "HC Delivery": "🚀 HC Delivery", "New Cards": "🆕 New Cards", "Pending": "⏳ Pending"}
        display_status = status_map.get(st_val, st_val)

        row_str = f"<tr style='background-color: {bg_color};'>"
        for col in EMAIL_COLUMNS:
            val = row[col]
            if col == "Case Description":
                if pd.isna(val) or str(val).strip() == "":
                    val = "<span style='color: #059669; font-weight: bold;'>🆕 First Time</span>"
                else:
                    val = f"<span style='color: #b45309;'>🔄 {val}</span>"
            elif col == "Product Status":
                val = display_status
            elif pd.isna(val):
                val = "-"
            row_str += f"<td>{val}</td>"
        row_str += "</tr>"
        rows_html += row_str

    header_html = "".join([f"<th>{col}</th>" for col in EMAIL_COLUMNS])

    return f"""
    <!DOCTYPE html>
    <html lang="ar">
    <head>
        <meta charset="UTF-8">
        <meta http-equiv="Content-Type" content="text/html; charset=utf-8">
        <style>
            body {{ font-family: Arial, sans-serif; background:#f3f4f6; padding:10px; direction: rtl; text-align: right; }}
            .container {{ background:white; padding:20px; border-radius:12px; border:1px solid #ddd; direction: ltr; }}
            .header {{ background:{color}; color:white; padding:20px; border-radius:12px; text-align:center; }}
            .cards {{ display:flex; gap:10px; margin:15px 0; flex-wrap:wrap; }}
            .card {{ flex:1; min-width:110px; background:#f8fafc; border:2px solid {color}; border-radius:10px; padding:10px; text-align:center; font-weight:700; font-size:11px; color:#1e293b; }}
            .card span {{ display:block; font-size:18px; margin-top:4px; }}
            table {{ width:100%; border-collapse:collapse; margin-top:10px; direction: rtl; }}
            th {{ background:{color}; color:white; padding:8px; font-size:11px; text-align:center; }}
            td {{ padding:6px; border:1px solid #e5e7eb; text-align:center; font-size:10px; font-weight:600; color:#334155; }}
            .badge-info {{ background:#eff6ff; color:#1e40af; padding:10px; border-radius:8px; text-align:center; margin-bottom:10px; font-weight:bold; border:1px solid #bfdbfe; }}
        </style>
    </head>
    <body>
    <div class="container">
        <div class="header">
            <h2 style="margin:0;">📦 Sales Delivery Report</h2>
            <div style="margin-top:10px;">Agent Code: {agent_code} | Team: {team_name}</div>
            <div>📅 {date_from:%d/%m/%Y} → {date_to:%d/%m/%Y}</div>
        </div>

        <div class="cards">
            <div class="card" style="border-color:#64748b">📊 Total <span>{total_rows}</span></div>
            <div class="card" style="border-color:#059669; background:#ecfdf5">🆕 First Time<span>{first_time_count}</span></div>
            <div class="card" style="border-color:#d97706; background:#fffbeb">🔄 Re-Attempts<span>{re_delivery_count}</span></div>
        </div>

        <div class="badge-info">
            Notice: 🆕 indicates first time delivery. 🔄 indicates previous delivery notes available.
        </div>

        <div class="cards">
            <div class="card">🚚 Delivery<span>{delivery_count}</span></div>
            <div class="card">🚀 HC Del.<span>{hc_delivery_count}</span></div>
            <div class="card">💳 Embossed<span>{embossed_count}</span></div>
            <div class="card">🆕 New Cards<span>{new_cards_count}</span></div>
            <div class="card">⏳ Pending<span>{pending_count}</span></div>
        </div>

        <h3 style="color:{color};text-align:center;">🚚 Courier × Status Summary</h3>
        {courier_status_html}

        <h3 style="color:{color};text-align:center;">📋 Detailed Report Table</h3>
        <table>
            <thead><tr>{header_html}</tr></thead>
            <tbody>{rows_html}</tbody>
        </table>

        <div style="text-align:center;margin-top:20px;font-size:12px;color:#6b7280; direction: ltr;">
            Generated Automatically | IT Department 👨‍💻 
        </div>
    </div>
    </body>
    </html>
    """

# ===============================
# Streamlit UI
# ===============================
st.sidebar.title("🎮 Control Panel")
with st.sidebar.expander("📁 File Upload", expanded=True):
    sales_file = st.file_uploader("Upload Sales Excel", type=["xlsx"])
    agents_file = st.file_uploader("Upload Agent Emails Excel", type=["xlsx"])

with st.sidebar.expander("📅 Date Range", expanded=True):
    date_from = st.date_input("From", value=date.today())
    date_to = st.date_input("To", value=date.today())

with st.sidebar.expander("📧 Email Configuration", expanded=True):
    manager_cc = st.text_input("Override Manager Email")
    send_manager_only = st.checkbox("📌 Send to Manager Only")

st.title("📧 Sales Delivery Automation")

if sales_file and agents_file:
    sales_df = pd.read_excel(sales_file)
    agents_df = pd.read_excel(agents_file)

    # تنظيف أسماء الأعمدة وحذف المسافات
    sales_df.columns = sales_df.columns.str.strip()
    agents_df.columns = agents_df.columns.str.strip()

    # --- التعديل الجوهري للتعامل مع التاريخ ---
    # تحويل العمود لتاريخ مع إجبار البرنامج على اعتبار الرقم الأول هو اليوم
    sales_df["Delivery Date"] = pd.to_datetime(sales_df["Delivery Date"], dayfirst=True, errors='coerce')

    # التأكد من حذف أي صفوف أصبح تاريخها غير صالح بعد التحويل
    sales_df = sales_df.dropna(subset=["Delivery Date"])

    # توحيد التنسيق ليصبح تاريخ فقط بدون وقت للمقارنة بدقة
    sales_df["Delivery Date"] = sales_df["Delivery Date"].dt.date
    # ----------------------------------------

    sales_df["Agent Code"] = sales_df["Agent Code"].astype(str).str.strip()
    agents_df["Agent Code"] = agents_df["Agent Code"].astype(str).str.strip()

    # الفلترة الآن تتم بين "date" و "date"
    filtered = sales_df[
        (sales_df["Delivery Date"] >= date_from) &
        (sales_df["Delivery Date"] <= date_to) &
        (sales_df["Product Status"].isin(ALLOWED_STATUS))
    ]

    merged = filtered.merge(agents_df, on="Agent Code", how="left")

    c1, c2 = st.columns(2)
    with c1:
        agent_codes = sorted(merged["Agent Code"].dropna().unique())
        selected_agents = st.multiselect("🧑‍💼 Select Agent Codes", agent_codes)
    with c2:
        # تأكد من وجود عمود Team Name في شيت المناديب
        if "Team Name" in merged.columns:
            team_names = sorted(merged["Team Name"].dropna().unique())
            selected_teams = st.multiselect("👥 Select Teams", team_names)
        else:
            selected_teams = []

    send_df = merged[
        (merged["Agent Code"].isin(selected_agents)) |
        (merged["Team Name"].isin(selected_teams))
    ] if "Team Name" in merged.columns else merged[merged["Agent Code"].isin(selected_agents)]

    if not send_df.empty:
        m1, m2, m3 = st.columns(3)
        m1.metric("Total Records", len(send_df))
        m2.metric("Agents Count", send_df["Agent Code"].nunique())
        m3.metric("Teams Count", send_df["Team Name"].nunique() if "Team Name" in send_df.columns else 0)

        tab1, tab2 = st.tabs(["📊 Data Preview", "🚀 Execution & Preview"])

        with tab1:
            st.dataframe(send_df, use_container_width=True)

        with tab2:
            col_btn1, col_btn2 = st.columns(2)
            with col_btn1:
                if st.button("👁️ Preview Example Email"):
                    sample_agent = list(send_df.groupby("Agent Code"))[0]
                    agent_code, data = sample_agent
                    team_name = data["Team Name"].iloc[0] if "Team Name" in data.columns else "Sales Team"
                    html_preview = build_html(agent_code, team_name, date_from, date_to, data[EMAIL_COLUMNS])
                    st.markdown("### 📧 Live Email Preview")
                    components.html(html_preview, height=600, scrolling=True)

            with col_btn2:
                if st.button("🚀 Start Bulk Mailing"):
                    progress_bar = st.progress(0)
                    groups = list(send_df.groupby("Agent Code"))
                    total = len(groups)
                    sent_count = 0
                    for i, (agent_code, data) in enumerate(groups):
                        agent_email = data["Email"].iloc[0]
                        manager_email = manager_cc if manager_cc else data["Manager Email"].iloc[0]
                        team_name = data["Team Name"].iloc[0] if "Team Name" in data.columns else "Sales Team"
                        subject = f"Agent {agent_code} | {team_name} | {date_from:%d/%m/%Y}"
                        html = build_html(agent_code, team_name, date_from, date_to, data[EMAIL_COLUMNS])

                        if send_manager_only:
                            success = send_email(to_email=manager_email, cc_email=None, subject=subject, html_body=html)
                        else:
                            success = send_email(to_email=agent_email, cc_email=manager_email, subject=subject, html_body=html)

                        if success: sent_count += 1
                        progress_bar.progress((i + 1) / total)
                    st.success(f"✅ Finished! Successfully sent {sent_count} emails.")
else:
    st.info("👋 Welcome! Please upload the Excel files in the sidebar to get started.")
