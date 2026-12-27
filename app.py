import streamlit as st
import pandas as pd
from database import init_db, add_request, update_request_status, update_stock
from analytics import get_requests_df, get_inventory_df, plot_issues_chart
import requests
from streamlit_js_eval import get_geolocation

st.set_page_config(page_title="MediRail Assist", page_icon="🚆", layout="wide")
init_db()

# Compact & clean CSS
# Compact & clean CSS (Dark + Light mode safe)
st.markdown("""
    <style>
        .block-container { padding-top: 1rem; padding-bottom: 1rem; }
        div[data-testid="stMetric"] {
            background-color: #f4f6f9;
            padding: 10px 14px;
            border-radius: 10px;
            border-left: 4px solid #1f77b4;
        }
        div[data-testid="stMetric"] label,
        div[data-testid="stMetric"] div[data-testid="stMetricValue"],
        div[data-testid="stMetric"] p {
            color: #111827 !important;
        }
        .info-card {
            background-color: #eef6ff;
            color: #0b2e59 !important;
            padding: 12px 16px;
            border-radius: 10px;
            border-left: 5px solid #0b5ed7;
            margin-bottom: 10px;
        }
        .info-card strong {
            color: #08203e !important;
        }
        .urgent-card {
            background-color: #fff0f0;
            color: #5c1010 !important;
            padding: 10px 14px;
            border-radius: 8px;
            border-left: 5px solid #d9534f;
            margin-bottom: 8px;
        }
        .urgent-card strong {
            color: #3d0808 !important;
        }
    </style>
""", unsafe_allow_html=True)

# Header & Accessibility controls
col_title, col_acc = st.columns([4, 1.3])
with col_title:
    st.title("🚆 MediRail Assist")
    st.caption("Onboard Train Medical Aid Compartment & Passenger Emergency Help")
with col_acc:
    large_text = st.toggle("🔠 Large Text Mode", value=False)
    if large_text:
        st.markdown("<style>html, body, [class*='css'] { font-size: 18px !important; }</style>", unsafe_allow_html=True)

# Quick helpline strip
st.error("🆘 **Emergency Helplines:** Rail Madad **139**  |  Medical / Ambulance **108 / 112**  |  Medical Compartment: **Coach M1 (Center of Train)**")

# 4 Main Tabs
tab1, tab2, tab3, tab4 = st.tabs([
    "🆘 Passenger Help",
    "👨‍⚕️ Staff Dashboard",
    "💊 Compartment Stock",
    "📖 First-Aid Guide"
])

# ---------------- TAB 1: PASSENGER HELP ----------------
with tab1:
    st.subheader("Request Onboard Medical Assistance / मेडिकल सहायता मांगें")
    with st.form("help_form", clear_on_submit=True):
        c1, c2, c3 = st.columns(3)
        train_no = c1.text_input("Train Number", value="12915")
        coach = c2.text_input("Coach (e.g., B2, S4)", placeholder="B2")
        seat = c3.text_input("Seat Number", placeholder="45")

        c4, c5, c6 = st.columns(3)
        passenger_name = c4.text_input("Passenger Name", placeholder="Optional")
        issue = c5.selectbox("Medical Issue (समस्या चुनें)", [
            "Fever / Headache",
            "BP / Dizziness",
            "Chest Pain / Cardiac",
            "Injury / Bleeding",
            "Asthma / Breathing",
            "Motion Sickness / Vomiting",
            "Low Sugar / Weakness",
            "Other"
        ])
        priority = c6.radio("Priority", ["Normal", "Urgent"], horizontal=True)

        medical_notes = st.text_input(
            "Ongoing Medicines / Allergies (Optional)",
            placeholder="e.g., Diabetic, BP patient, Penicillin allergy"
        )
        submitted = st.form_submit_button("🚨 Send Request to Medical Compartment", use_container_width=True)

        if submitted:
            if not coach.strip() or not seat.strip():
                st.warning("Please enter Coach and Seat Number so staff can reach you.")
            else:
                add_request(
                    train_no.strip(), coach.strip().upper(), seat.strip(),
                    passenger_name.strip() or "Passenger", issue, priority, medical_notes.strip()
                )
                st.success(f"✅ Request sent! Medical staff from **Coach M1** will reach **Coach {coach.upper()}, Seat {seat}** shortly.")
                st.info("💡 Tab tak **📖 First-Aid Guide** tab me immediate care steps dekh sakte hain.")

# ---------------- TAB 2: STAFF DASHBOARD ----------------
with tab2:
    # Next Station Hospital Info Box
    # Live Device GPS Location (Real-time, No API key needed)
    st.subheader("📍 Live Device GPS Location")
    loc = get_geolocation()

    if loc and "coords" in loc:
        lat = loc["coords"]["latitude"]
        lon = loc["coords"]["longitude"]

        try:
            url = f"https://nominatim.openstreetmap.org/reverse?lat={lat}&lon={lon}&format=json"
            headers = {"User-Agent": "MediRailAssist/1.0"}
            res = requests.get(url, headers=headers, timeout=5).json()
            address = res.get("display_name", "Location fetched")
        except Exception:
            address = f"Lat: {lat:.4f}, Lon: {lon:.4f}"

        st.markdown(f"""
            <div class="info-card">
                <strong>✅ Live Location Detected:</strong> {address}<br>
                <strong>Coordinates:</strong> {lat:.5f}, {lon:.5f}
            </div>
        """, unsafe_allow_html=True)

        map_df = pd.DataFrame({"lat": [lat], "lon": [lon]})
        st.map(map_df, zoom=12)
    else:
        st.info("Browser se Location permission allow karo — live GPS aur map yahan dikhega.")

    req_df = get_requests_df()

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Requests", len(req_df))
    m2.metric("Pending", int((req_df["status"] == "Pending").sum()) if not req_df.empty else 0)
    m3.metric("Urgent Active", int(((req_df["priority"] == "Urgent") & (req_df["status"] != "Resolved")).sum()) if not req_df.empty else 0)
    m4.metric("Resolved", int((req_df["status"] == "Resolved").sum()) if not req_df.empty else 0)

    if req_df.empty:
        st.info("No requests yet.")
    else:
        col_list, col_chart = st.columns([3, 2])
        with col_list:
            st.markdown("**Incoming Requests (Latest First)**")
            for _, row in req_df.iterrows():
                badge = "🔴 URGENT" if row["priority"] == "Urgent" else "🟡 Normal"
                with st.expander(f"{badge} | Coach {row['coach']}-{row['seat']} | {row['issue']} ({row['status']})"):
                    st.write(f"**Passenger:** {row['passenger_name']} | **Train:** {row['train_no']} | **Time:** {row['created_at']}")
                    if row["medical_notes"]:
                        st.markdown(f"<div class='urgent-card'><strong>Medical Notes:</strong> {row['medical_notes']}</div>", unsafe_allow_html=True)
                    new_status = st.selectbox(
                        "Update Status",
                        ["Pending", "On the Way", "Resolved"],
                        index=["Pending", "On the Way", "Resolved"].index(row["status"]),
                        key=f"status_{row['id']}"
                    )
                    if st.button("Save Status", key=f"btn_{row['id']}"):
                        update_request_status(row["id"], new_status)
                        st.rerun()

        with col_chart:
            st.markdown("**Quick Analytics**")
            fig = plot_issues_chart(req_df)
            st.pyplot(fig)

# ---------------- TAB 3: COMPARTMENT STOCK ----------------
with tab3:
    st.subheader("Train Medical Compartment (Coach M1) Inventory")
    inv_df = get_inventory_df()

    low_stock = inv_df[inv_df["quantity"] <= inv_df["min_threshold"]]
    if not low_stock.empty:
        st.warning(f"⚠️ **Low Stock Alert (Refill at Ratlam Jn):** {', '.join(low_stock['item_name'].tolist())}")

    for _, item in inv_df.iterrows():
        c1, c2, c3, c4 = st.columns([3, 3, 1, 1])
        c1.write(f"**{item['item_name']}**  \n*{item['category']}*")

        # Visual progress bar (capped at 100%)
        max_display = max(item["min_threshold"] * 4, item["quantity"], 10)
        ratio = min(item["quantity"] / max_display, 1.0)
        with c2:
            st.write(f"Stock: **{item['quantity']}** (Min: {item['min_threshold']})")
            st.progress(ratio)

        if c3.button("➖ Use 1", key=f"minus_{item['id']}"):
            update_stock(item["id"], item["quantity"] - 1)
            st.rerun()
        if c4.button("➕ Refill 5", key=f"plus_{item['id']}"):
            update_stock(item["id"], item["quantity"] + 5)
            st.rerun()
        st.divider()

# ---------------- TAB 4: FIRST-AID GUIDE ----------------
with tab4:
    st.subheader("📖 Quick First-Aid Guide (Jab tak staff pahunche)")
    st.caption("Ye sirf immediate help ke liye hai. Critical case me turant **Urgent** request bhejein ya **139 / 108** par call karein.")

    col_a, col_b = st.columns(2)
    with col_a:
        with st.expander("❤️ Chest Pain / Cardiac", expanded=True):
            st.markdown("""
            1. Patient ko **aaram se baithayein** (kamar ke peeche support dein), chalne na dein.
            2. Tight kapde (collar/belt) dheele kar dein.
            3. Shant rehne ko kahein aur turant **Urgent** request + next station hospital alert bhejein.
            """)
        with st.expander("🩸 Injury / Bleeding"):
            st.markdown("""
            1. Saaf kapde ya bandage se **seedha pressure** dekar bleeding rokein.
            2. Agar haath/pair par chot hai, to use heart level se thoda upar rakhein.
            3. Purana kapda hataye bina upar se naya bandage lagayein agar bleeding na ruke.
            """)
        with st.expander("🫁 Asthma / Breathing Problem"):
            st.markdown("""
            1. Patient ko **seedha baithayein** (letayein nahi).
            2. Agar unke paas inhaler hai to use lene me help karein.
            3. Khidki ya fan se fresh air dein aur turant staff ko bulayein.
            """)

    with col_b:
        with st.expander("🍬 Low Sugar / Dizziness", expanded=True):
            st.markdown("""
            1. Agar patient hosh me hai, to **meetha paani, glucose, juice, ya toffee** dein.
            2. Unhe aaram se baithayein ya pair thode upar karke letayein.
            3. 10–15 minute baad haalat check karein aur agar sudhar na ho to urgent help bulayein.
            """)
        with st.expander("🤢 Motion Sickness / Vomiting"):
            st.markdown("""
            1. Thoda-thoda **ORS ya saaf paani** sip karne ko dein.
            2. Heavy/oily khana bilkul na dein.
            3. Patient ko window side fresh air me baithayein aur seedha dekhne ko kahein.
            """)
        with st.expander("😵 Fainting (Behoshi)"):
            st.markdown("""
            1. Patient ko seedha letayein aur **pair ~1 foot upar** rakhein.
            2. Tight kapde dheele karein aur aas-paas bheed na lagne dein.
            3. Behosh insaan ko kuch bhi khane/peene ko **bilkul na dein**.
            """)