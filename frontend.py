import pandas as pd
import plotly.express as px
import requests
import streamlit as st

API_BASE_URL = "http://127.0.0.1:8004"

st.set_page_config(
    page_title="Quiet Attic Films | Studio Management",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

    .hero-banner {
        background: linear-gradient(135deg, #18181b 0%, #881337 55%, #e11d48 100%);
        padding: 1.8rem 2rem;
        border-radius: 16px;
        color: white;
        margin-bottom: 1.5rem;
        box-shadow: 0 10px 25px -5px rgba(225, 29, 72, 0.28);
    }
    .hero-banner h1 { margin: 0; font-size: 1.9rem; font-weight: 700; }
    .hero-banner p { margin: 0.4rem 0 0 0; color: #ffe4e6; font-size: 0.98rem; }

    .kpi-card {
        background: rgba(255, 255, 255, 0.04);
        border: 1px solid rgba(148, 163, 184, 0.2);
        border-radius: 14px;
        padding: 1.2rem 1.4rem;
    }
    .kpi-label { font-size: 0.82rem; text-transform: uppercase; letter-spacing: 0.06em; color: #94a3b8; font-weight: 600; }
    .kpi-value { font-size: 1.85rem; font-weight: 700; margin-top: 0.25rem; color: #fb7185; }

    .studio-card {
        background: rgba(24, 24, 27, 0.55);
        border: 1px solid rgba(251, 113, 133, 0.25);
        border-radius: 14px;
        padding: 1.2rem;
        margin-bottom: 1rem;
    }
    .badge {
        display: inline-block;
        padding: 0.2rem 0.65rem;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 600;
        background: rgba(251, 113, 133, 0.15);
        color: #fda4af;
        border: 1px solid rgba(251, 113, 133, 0.35);
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def api_get(endpoint: str):
    try:
        r = requests.get(f"{API_BASE_URL}{endpoint}", timeout=4)
        return (r.json(), None) if r.status_code == 200 else (None, r.json().get("detail", "Error"))
    except requests.exceptions.RequestException as e:
        return None, str(e)


def api_post(endpoint: str, payload: dict):
    try:
        r = requests.post(f"{API_BASE_URL}{endpoint}", json=payload, timeout=4)
        return (r.json(), None) if r.status_code in (200, 201) else (None, r.json().get("detail", "Error"))
    except requests.exceptions.RequestException as e:
        return None, str(e)


with st.sidebar:
    st.markdown("## 🎬 Quiet Attic Films")
    st.caption("FastAPI + SQLite + Streamlit")
    health, health_err = api_get("/health")
    if health:
        st.success("● API Connected (Port 8004)")
    else:
        st.error("● API Offline")
    st.divider()
    page = st.radio(
        "Navigation",
        [
            "📊 Studio Dashboard",
            "🎥 Productions & Clients",
            "📍 Locations & Props",
            "👥 Crew & Staff",
        ],
        label_visibility="collapsed",
    )

st.markdown(
    """
    <div class="hero-banner">
        <h1>🎬 Quiet Attic Films — Production Hub</h1>
        <p>End-to-End Film Production • Client Management • Locations, Crew & Props</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if health_err:
    st.warning("FastAPI backend is offline. Start it with `uvicorn api:app --port 8004`.")
    st.stop()

clients, _ = api_get("/clients")
productions, _ = api_get("/productions")
locations, _ = api_get("/locations")
staff, _ = api_get("/staff")
properties, _ = api_get("/properties")

clients = clients or []
productions = productions or []
locations = locations or []
staff = staff or []
properties = properties or []


if page == "📊 Studio Dashboard":
    total_budget = sum(p["budget"] for p in productions)
    c1, c2, c3, c4 = st.columns(4)
    c1.markdown(f'<div class="kpi-card"><div class="kpi-label">Active Productions</div><div class="kpi-value">{len(productions)}</div></div>', unsafe_allow_html=True)
    c2.markdown(f'<div class="kpi-card"><div class="kpi-label">Total Budget</div><div class="kpi-value">Rs. {total_budget:,.0f}</div></div>', unsafe_allow_html=True)
    c3.markdown(f'<div class="kpi-card"><div class="kpi-label">Clients</div><div class="kpi-value">{len(clients)}</div></div>', unsafe_allow_html=True)
    c4.markdown(f'<div class="kpi-card"><div class="kpi-label">Crew & Locations</div><div class="kpi-value">{len(staff) + len(locations)}</div></div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    col_l, col_r = st.columns(2)
    with col_l:
        st.subheader("💰 Production Budgets")
        if productions:
            df_p = pd.DataFrame(productions)
            fig = px.bar(df_p, x="title", y="budget", color="production_type", hover_data=["client_name", "status"])
            fig.update_layout(margin=dict(t=20, b=20, l=20, r=20), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig, use_container_width=True)
    with col_r:
        st.subheader("🎥 Productions by Status")
        if productions:
            df_p = pd.DataFrame(productions)
            counts = df_p["status"].value_counts().reset_index()
            counts.columns = ["Status", "Count"]
            fig_p = px.pie(counts, names="Status", values="Count", hole=0.45)
            fig_p.update_layout(margin=dict(t=20, b=20, l=20, r=20), paper_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig_p, use_container_width=True)


elif page == "🎥 Productions & Clients":
    t_prod, t_cli = st.tabs(["🎬 Productions", "🏢 Clients"])
    with t_prod:
        c1, c2 = st.columns([1.4, 1])
        with c1:
            for p in productions:
                st.markdown(
                    f'<div class="studio-card"><span class="badge">{p["status"]}</span> '
                    f'<strong>{p["production_id"]} — {p["title"]}</strong>'
                    f'<p style="margin:0.4rem 0 0 0; color:#94a3b8;">{p["production_type"]} • Client: {p.get("client_name", p["client_id"])} • Budget: Rs. {p["budget"]:,.0f}</p></div>',
                    unsafe_allow_html=True,
                )
        with c2:
            with st.form("add_prod", clear_on_submit=True):
                st.subheader("➕ New Production")
                p_id = st.text_input("Production ID", placeholder="PR-004")
                p_title = st.text_input("Title", placeholder="Tea Heritage Ad")
                p_type = st.selectbox("Type", ["TV Commercial", "Documentary", "Music Video", "Feature Film"])
                p_budget = st.number_input("Budget (Rs.)", min_value=0.0, value=1000000.0, step=50000.0)
                p_cli = st.selectbox("Client", [c["client_id"] for c in clients] if clients else ["CL-001"])
                p_stat = st.selectbox("Status", ["Pre-Production", "In Production", "Post-Production", "Completed"])
                if st.form_submit_button("Create Production", type="primary", use_container_width=True):
                    _, err = api_post("/productions", {"production_id": p_id, "title": p_title, "production_type": p_type, "budget": float(p_budget), "client_id": p_cli, "status": p_stat})
                    if err:
                        st.error(err)
                    else:
                        st.success("Production created!")
                        st.rerun()
    with t_cli:
        c1, c2 = st.columns([1.4, 1])
        with c1:
            if clients:
                st.dataframe(pd.DataFrame(clients), use_container_width=True, hide_index=True)
        with c2:
            with st.form("add_cli", clear_on_submit=True):
                st.subheader("➕ New Client")
                c_id = st.text_input("Client ID", placeholder="CL-004")
                c_name = st.text_input("Client Name", placeholder="Serendib Holidays")
                c_num = st.text_input("Contact Number", placeholder="0112998877")
                c_mail = st.text_input("Email", placeholder="info@serendib.lk")
                c_city = st.text_input("City", placeholder="Colombo")
                if st.form_submit_button("Add Client", type="primary", use_container_width=True):
                    _, err = api_post("/clients", {"client_id": c_id, "client_name": c_name, "contact_number": c_num, "email": c_mail, "city": c_city})
                    if err:
                        st.error(err)
                    else:
                        st.success("Client added!")
                        st.rerun()


elif page == "📍 Locations & Props":
    t_loc, t_prp = st.tabs(["📍 Shooting Locations", "🎭 Props & Equipment"])
    with t_loc:
        if locations:
            st.dataframe(pd.DataFrame(locations), use_container_width=True, hide_index=True)
    with t_prp:
        if properties:
            st.dataframe(pd.DataFrame(properties), use_container_width=True, hide_index=True)


elif page == "👥 Crew & Staff":
    c1, c2 = st.columns([1.4, 1])
    with c1:
        if staff:
            st.dataframe(pd.DataFrame(staff), use_container_width=True, hide_index=True)
    with c2:
        with st.form("add_staff", clear_on_submit=True):
            st.subheader("➕ Add Crew Member")
            s_id = st.text_input("Staff ID", placeholder="STF-04")
            s_name = st.text_input("Name", placeholder="Amali Perera")
            s_role = st.selectbox("Role", ["Director", "Cinematographer", "Sound Engineer", "Editor", "Lighting Tech"])
            s_rate = st.number_input("Daily Rate (Rs.)", min_value=0.0, value=18000.0, step=1000.0)
            s_phone = st.text_input("Phone", placeholder="0778889900")
            if st.form_submit_button("Add Staff", type="primary", use_container_width=True):
                _, err = api_post("/staff", {"staff_id": s_id, "staff_name": s_name, "role": s_role, "daily_rate": float(s_rate), "phone": s_phone})
                if err:
                    st.error(err)
                else:
                    st.success("Staff member added!")
                    st.rerun()
