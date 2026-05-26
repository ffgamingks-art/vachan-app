import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime, date

# 1. Page Config
st.set_page_config(page_title="Vachan - Premium Commitment Tracker", layout="wide")

# Custom CSS for Premium Dark UI & Glassmorphism Cards
st.markdown("""
    <style>
    /* Main Background & Font Styling */
    .stApp {
        background-color: #0f172a;
        color: #f8fafc;
    }
    
    /* Custom Header Styling */
    .main-title {
        font-size: 2.8rem;
        font-weight: 800;
        background: linear-gradient(to right, #38bdf8, #818cf8);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.2rem;
    }
    
    /* Metric Cards Styling */
    div[data-testid="stMetric"] {
        background: rgba(30, 41, 59, 0.7);
        padding: 15px 20px;
        border-radius: 12px;
        border: 1px solid rgba(255, 255, 255, 0.05);
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.2);
    }
    
    /* Dynamic Commitment Cards */
    .vachan-card {
        background: rgba(30, 41, 59, 0.5);
        padding: 20px;
        border-radius: 12px;
        margin-bottom: 18px;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.15);
        border: 1px solid rgba(255, 255, 255, 0.05);
        transition: transform 0.2s ease;
    }
    .vachan-card:hover {
        transform: translateY(-2px);
    }
    
    /* Border Accents for Status */
    .status-pending { border-left: 6px solid #fbbf24; }
    .status-accepted { border-left: 6px solid #10b981; }
    .status-rejected { border-left: 6px solid #ef4444; }
    
    .card-meta {
        font-size: 0.85rem;
        color: #94a3b8;
        margin-bottom: 8px;
    }
    .card-title {
        font-size: 1.3rem;
        font-weight: 700;
        color: #f1f5f9;
        margin-bottom: 10px;
    }
    .card-details {
        background: rgba(15, 23, 42, 0.6);
        padding: 12px;
        border-radius: 8px;
        font-size: 0.95rem;
        color: #cbd5e1;
        border: 1px solid rgba(255, 255, 255, 0.02);
    }
    </style>
""", unsafe_allow_html=True)

# 2. Database Setup
conn = sqlite3.connect('vachan_data.db', check_same_thread=False)
c = conn.cursor()

c.execute('''
    CREATE TABLE IF NOT EXISTS commitments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        sales_person TEXT,
        client_name TEXT,
        promise_details TEXT,
        deadline DATE,
        status TEXT,
        logged_time TIMESTAMP
    )
''')
conn.commit()

# 3. Header Section
st.markdown('<h1 class="main-title">🤝 Vachan</h1>', unsafe_allow_html=True)
st.markdown('<p style="color: #94a3b8; font-size: 1.1rem; margin-bottom: 2rem;">The Digital Handshake — Cross-Department Commitment Tracker</p>', unsafe_allow_html=True)

# 4. Sidebar Navigation
st.sidebar.markdown('<h2 style="color: #38bdf8;">🧭 Navigation</h2>', unsafe_allow_html=True)
menu = ["Log New Promise (Sales)", "Pending Approvals (Production)", "Dashboard & Accountability"]
choice = st.sidebar.selectbox("Choose Department View", menu, label_visibility="collapsed")

# --- 1. LOG NEW PROMISE (SALES PORTAL) ---
if choice == "Log New Promise (Sales)":
    st.markdown('<h3 style="color: #38bdf8; font-weight:700;">📢 Log a New Client Commitment</h3>', unsafe_allow_html=True)
    
    with st.form("sales_form", clear_on_submit=True):
        col_s1, col_s2 = st.columns(2)
        with col_s1:
            sales_person = st.text_input("Your Name (Sales Executive)")
            client_name = st.text_input("Client/Customer Name")
        with col_s2:
            deadline = st.date_input("Promised Delivery Date", min_value=date.today())
            
        promise_details = st.text_area("What exact promise did you give to the client?")
        
        st.markdown('<div style="margin-top: 10px;"></div>', unsafe_allow_html=True)
        submit_btn = st.form_submit_button("🚀 Lock Commitment & Send Alert")
        
        if submit_btn:
            if sales_person and client_name and promise_details:
                c.execute('''
                    INSERT INTO commitments (sales_person, client_name, promise_details, deadline, status, logged_time)
                    VALUES (?, ?, ?, ?, 'Pending Approval', ?)
                ''', (sales_person, client_name, promise_details, str(deadline), datetime.now()))
                conn.commit()
                st.success(f"🔥 Live handshake request generated for {client_name}!")
                st.rerun()
            else:
                st.error("Please fill all fields to lock accountability.")

# --- 2. PENDING APPROVALS (PRODUCTION PORTAL) ---
elif choice == "Pending Approvals (Production)":
    st.markdown('<h3 style="color: #fbbf24; font-weight:700;">🛠️ Production Verification Desk</h3>', unsafe_allow_html=True)
    st.markdown('<p style="color: #94a3b8;">Accept responsibility or reject immediately to avoid verbal fights later.</p>', unsafe_allow_html=True)
    
    df_pending = pd.read_sql_query("SELECT * FROM commitments WHERE status='Pending Approval'", conn)
    
    if df_pending.empty:
        st.info("🎉 Relax! Zero pending verification requests. Production is completely synced.")
    else:
        for index, row in df_pending.iterrows():
            # UI Card Injection
            st.markdown(f"""
                <div class="vachan-card status-pending">
                    <div class="card-meta">👤 Requested by: <b>{row['sales_person']}</b> | 📅 Target Date: <span style="color: #fbbf24; font-weight: bold;">{row['deadline']}</span></div>
                    <div class="card-title">📦 Client: {row['client_name']}</div>
                    <div class="card-details"><b>Commitment Details:</b><br>{row['promise_details']}</div>
                </div>
            """, unsafe_allow_html=True)
            
            # Action Buttons below each card
            c1, c2, _ = st.columns([1, 1, 3])
            with c1:
                if st.button(f"✅ Accept Promise", key=f"acc_{row['id']}", use_container_width=True):
                    c.execute("UPDATE commitments SET status='Accepted/In Progress' WHERE id=?", (row['id'],))
                    conn.commit()
                    st.success("Locked in!")
                    st.rerun()
            with c2:
                if st.button(f"❌ Cannot Deliver", key=f"rej_{row['id']}", use_container_width=True):
                    c.execute("UPDATE commitments SET status='Rejected by Production' WHERE id=?", (row['id'],))
                    conn.commit()
                    st.warning("Rejected!")
                    st.rerun()
            st.markdown('<div style="margin-bottom: 25px;"></div>', unsafe_allow_html=True)

# --- 3. DASHBOARD & ACCOUNTABILITY REPORT ---
elif choice == "Dashboard & Accountability":
    st.markdown('<h3 style="color: #818cf8; font-weight:700;">📊 Factory-wide Accountability Analytics</h3>', unsafe_allow_html=True)
    
    # Live stats
    total_promises = pd.read_sql_query("SELECT COUNT(*) as count FROM commitments", conn).iloc[0]['count']
    pending_count = pd.read_sql_query("SELECT COUNT(*) as count FROM commitments WHERE status='Pending Approval'", conn).iloc[0]['count']
    active_count = pd.read_sql_query("SELECT COUNT(*) as count FROM commitments WHERE status='Accepted/In Progress'", conn).iloc[0]['count']
    rejected_count = pd.read_sql_query("SELECT COUNT(*) as count FROM commitments WHERE status='Rejected by Production'", conn).iloc[0]['count']
    
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Commitments", total_promises)
    m2.metric("Pending Handshake", pending_count)
    m3.metric("Locked & In Progress", active_count)
    m4.metric("Saved from Failure", rejected_count)
    
    st.markdown('<br><h4 style="color: #f1f5f9;">📋 Active Live Ledger</h4>', unsafe_allow_html=True)
    
    df_all = pd.read_sql_query("SELECT sales_person as 'Sales Exec', client_name as 'Client', promise_details as 'Promise', deadline as 'Deadline', status as 'Status' FROM commitments ORDER BY id DESC", conn)
    
    if not df_all.empty:
        # Render a clean custom look for data overview
        for index, row in df_all.iterrows():
            status_class = "status-pending"
            if row['Status'] == 'Accepted/In Progress': status_class = "status-accepted"
            elif row['Status'] == 'Rejected by Production': status_class = "status-rejected"
            
            st.markdown(f"""
                <div class="vachan-card {status_class}">
                    <div class="card-meta"><b>{row['Sales Exec']}</b> ➡️ <b>{row['Status']}</b> | 📅 Deadline: {row['Deadline']}</div>
                    <div class="card-title">Client: {row['Client']}</div>
                    <div style="font-size: 0.9rem; color: #cbd5e1;">{row['Promise']}</div>
                </div>
            """, unsafe_allow_html=True)
    else:
        st.info("No logs generated inside the system yet.")