import streamlit as st
import pandas as pd
import os
from datetime import datetime
from tasks import calculate_priority, build_translation_task, build_sentiment_task, build_chatbot_task
from crewai import Crew
from crew_runner import run_pipeline
from locations import get_coords
from fpdf import FPDF

st.set_page_config(page_title="GPI Outreach Intelligence | Cloud Counselage", page_icon="🤖", layout="wide")

st.markdown("""
    <style>
    .main-header { font-size: 2.2rem; font-weight: 700; color: #1a1a2e; margin-bottom: 0px; }
    .sub-header { font-size: 1rem; color: #6c757d; margin-top: 0px; }
    .stTabs [data-baseweb="tab-list"] { gap: 8px; }
    .stTabs [data-baseweb="tab"] { background-color: #f0f2f6; border-radius: 8px 8px 0 0; padding: 10px 20px; }
    .email-mockup {
        background: #ffffff; color: #1a1a1a; border-radius: 10px; padding: 20px;
        border: 1px solid #ddd; font-family: Arial, sans-serif; max-width: 500px;
    }
    .email-header { border-bottom: 1px solid #eee; padding-bottom: 10px; margin-bottom: 10px; font-size: 0.85rem; color: #555; }
    .mode-card {
        padding: 30px; border-radius: 12px; text-align: center; border: 2px solid #eee;
    }
    </style>
""", unsafe_allow_html=True)

REQUIRED_COLUMNS = {"name", "age", "location", "education", "interest_area", "employment_status", "first_gen_learner", "digital_access", "language_preference", "contact"}
EMP_OPTIONS = ["Student", "Final-year Student", "Unemployed", "Employed"]
YN_OPTIONS = ["Yes", "No"]
DA_OPTIONS = ["Low", "Medium", "High"]
LANG_OPTIONS = ["Regional", "English"]
STATUS_OPTIONS = ["New", "Queued", "Contacted", "Enrolled", "Follow-up Sent", "Not Interested"]

col_logo, col_title = st.columns([1, 8])
with col_logo:
    st.markdown("### 🤖")
with col_title:
    st.markdown('<p class="main-header">Automated Outreach & Enrollment Agents</p>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Cloud Counselage · IAC Vision 2030 · Global Professional Internship (GPI)</p>', unsafe_allow_html=True)
st.markdown("---")

# ---------- MODE SELECTOR ----------
if "mode" not in st.session_state:
    st.session_state.mode = None

if st.session_state.mode is None:
    st.markdown("### Who are you?")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown('<div class="mode-card">', unsafe_allow_html=True)
        st.markdown("#### 🙋 I'm a Candidate")
        st.write("Check your priority score and ask questions about GPI.")
        if st.button("Continue as Candidate", use_container_width=True, type="primary"):
            st.session_state.mode = "candidate"
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)
    with c2:
        st.markdown('<div class="mode-card">', unsafe_allow_html=True)
        st.markdown("#### 🛠️ I'm the Admin / Team")
        st.write("Manage leads, run the agent pipeline, view analytics.")
        if st.button("Continue as Admin", use_container_width=True, type="primary"):
            st.session_state.mode = "admin"
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)
    st.stop()

# Switch mode button (always visible once a mode is picked)
top_c1, top_c2 = st.columns([6, 1])
with top_c2:
    if st.button("🔄 Switch Mode"):
        st.session_state.mode = None
        st.rerun()

# =========================================================
# CANDIDATE MODE
# =========================================================
if st.session_state.mode == "candidate":
    st.info("GPI is **free** with **no selection criteria** — everyone is welcome. This just shows your outreach priority.")

    tab_check, tab_chat = st.tabs(["🎯 Check My Priority", "💬 Ask a Question"])

    with tab_check:
        c1, c2 = st.columns(2)
        with c1:
            chk_employment = st.selectbox("Current Status", EMP_OPTIONS)
            chk_first_gen = st.selectbox("Are you a first-generation learner?", YN_OPTIONS)
        with c2:
            chk_digital = st.selectbox("How would you rate your digital access?", DA_OPTIONS)
            chk_language = st.selectbox("Preferred Language", LANG_OPTIONS)

        if st.button("Check My Priority", type="primary", use_container_width=True):
            temp_lead = {
                "employment_status": chk_employment, "first_gen_learner": chk_first_gen,
                "digital_access": chk_digital, "language_preference": chk_language,
            }
            score, tier, reason = calculate_priority(temp_lead)
            st.success("✅ You're eligible for GPI — everyone is!")
            tier_color = {"High Priority": "🔴", "Medium Priority": "🟡", "Low Priority": "🟢"}
            st.markdown(f"### {tier_color.get(tier,'')} {tier} — Score: {score}/100")
            st.progress(score / 100)
            st.caption(reason)
            st.markdown("👉 [Apply to GPI here](https://www.industryacademiacommunity.com/courses/Internships)")

    with tab_chat:
        st.caption("Ask anything about the GPI program.")
        if "chat_history" not in st.session_state:
            st.session_state.chat_history = []
        for role, msg in st.session_state.chat_history:
            with st.chat_message(role):
                st.write(msg)
        user_q = st.chat_input("Ask a question about GPI...")
        if user_q:
            st.session_state.chat_history.append(("user", user_q))
            with st.chat_message("user"):
                st.write(user_q)
            history_text = "\n".join([f"{r}: {m}" for r, m in st.session_state.chat_history[-6:]])
            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    task = build_chatbot_task(user_q, history_text)
                    crew = Crew(agents=[task.agent], tasks=[task], verbose=False)
                    answer = str(crew.kickoff())
                st.write(answer)
            st.session_state.chat_history.append(("assistant", answer))

# =========================================================
# ADMIN MODE
# =========================================================
elif st.session_state.mode == "admin":

    with st.sidebar:
        st.header("Control Panel")
        st.markdown("#### 📁 Data Source")
        uploaded_file = st.file_uploader("Upload a leads CSV (optional)", type=["csv"])

        active_csv = "leads.csv"
        upload_valid = True
        if uploaded_file is not None:
            try:
                preview_df = pd.read_csv(uploaded_file)
                missing = REQUIRED_COLUMNS - set(preview_df.columns)
                if missing:
                    st.error(f"Missing columns: {', '.join(missing)}")
                    upload_valid = False
                else:
                    uploaded_file.seek(0)
                    with open("uploaded_leads.csv", "wb") as f:
                        f.write(uploaded_file.getbuffer())
                    active_csv = "uploaded_leads.csv"
                    st.success(f"Using: {uploaded_file.name}")
            except Exception as e:
                st.error(f"Could not read CSV: {e}")
                upload_valid = False
        else:
            st.caption("Using default `leads.csv`")

        run_button = st.button("▶️  Run Agent Pipeline", use_container_width=True, type="primary", disabled=not upload_valid)

        with st.expander("ℹ️ About this system"):
            st.markdown("""
            **Pipeline:**
            1. Priority Scoring (rule engine)
            2. Outreach Agent (AI)
            3. Nurturing Agent (AI)

            **Note:** GPI has no selection criteria. Scoring only decides outreach order, based on first-gen learner status, digital access, language preference, and employment urgency — not income or location alone.

            🔗 [IAC Vision 2030](https://www.cloudcounselage.com/vision2030)
            🔗 [Apply to GPI](https://www.industryacademiacommunity.com/courses/Internships)
            """)
        st.caption(f"Last updated: {datetime.now().strftime('%d %b %Y, %I:%M %p')}")

    if run_button:
        progress_bar = st.progress(0, text="Starting pipeline...")
        def update_progress(i, total, msg):
            pct = int(((i + 1) / total) * 100)
            progress_bar.progress(pct, text=f"[{i+1}/{total}] {msg}")
        df_result = run_pipeline(active_csv, progress_callback=update_progress)
        df_result.to_csv("leads_output.csv", index=False)
        progress_bar.progress(100, text="Done!")
        st.toast("Pipeline completed successfully!", icon="✅")

    output_file = "leads_output.csv"
    source_csv = active_csv if os.path.exists(active_csv) else "leads.csv"

    admin_tab1, admin_tab2, admin_tab3, admin_tab4 = st.tabs(
        ["👥 Manage Leads", "📊 Results & Insights", "🔍 Lead Deep-Dive", "⬇️ Export"]
    )

    # ---- TAB 1: Unified Add/Edit/Delete via data_editor ----
    with admin_tab1:
        st.markdown("#### Manage Your Lead List")
        st.caption("Add, edit, or delete rows directly. Click the ➕ at the bottom to add a row, or the 🗑️ next to a row to delete it. Click 'Save Changes' when done.")

        raw_df = pd.read_csv(source_csv)
        for col, default in [("employment_status", "Student"), ("first_gen_learner", "No"),
                              ("digital_access", "Medium"), ("language_preference", "English"),
                              ("status", "New")]:
            if col not in raw_df.columns:
                raw_df[col] = default

        edited_df = st.data_editor(
            raw_df,
            num_rows="dynamic",
            use_container_width=True,
            hide_index=True,
            column_config={
                "employment_status": st.column_config.SelectboxColumn(options=EMP_OPTIONS),
                "first_gen_learner": st.column_config.SelectboxColumn(options=YN_OPTIONS),
                "digital_access": st.column_config.SelectboxColumn(options=DA_OPTIONS),
                "language_preference": st.column_config.SelectboxColumn(options=LANG_OPTIONS),
                "status": st.column_config.SelectboxColumn(options=STATUS_OPTIONS),
            },
            key="leads_editor"
        )

        if st.button("💾 Save Changes", type="primary", use_container_width=True):
            edited_df.to_csv(source_csv, index=False)
            st.success("Saved! Run the pipeline to process new/updated leads.")
            st.rerun()

    # ---- TAB 2: Results + Insights (merged: table + map + charts) ----
    with admin_tab2:
        if os.path.exists(output_file):
            df = pd.read_csv(output_file)

            k1, k2, k3, k4, k5 = st.columns(5)
            k1.metric("Total Leads", len(df))
            k2.metric("🔴 High", (df["priority_tier"] == "High Priority").sum())
            k3.metric("🟡 Medium", (df["priority_tier"] == "Medium Priority").sum())
            k4.metric("🟢 Low", (df["priority_tier"] == "Low Priority").sum())
            k5.metric("✅ Enrolled", (df["status"] == "Enrolled").sum())
            st.markdown("---")

            view = st.radio("View", ["📋 Table", "🗺️ Map", "📈 Charts"], horizontal=True)

            if view == "📋 Table":
                col_f1, col_f2 = st.columns(2)
                with col_f1:
                    tier_filter = st.multiselect("Priority", df["priority_tier"].unique(), default=list(df["priority_tier"].unique()))
                with col_f2:
                    status_filter = st.multiselect("Status", df["status"].unique(), default=list(df["status"].unique()))
                filtered = df[df["priority_tier"].isin(tier_filter) & df["status"].isin(status_filter)]
                st.dataframe(
                    filtered[["name", "age", "location", "digital_access", "employment_status", "priority_score", "priority_tier", "status"]],
                    use_container_width=True, hide_index=True,
                    column_config={"priority_score": st.column_config.ProgressColumn("Priority", min_value=0, max_value=100)}
                )

            elif view == "🗺️ Map":
                map_data = df.copy()
                coords = map_data["location"].apply(get_coords)
                map_data["lat"] = coords.apply(lambda x: x[0])
                map_data["lon"] = coords.apply(lambda x: x[1])
                st.map(map_data[["lat", "lon"]], size=20)
                st.markdown("**🏆 Region Leaderboard**")
                leaderboard = df.groupby("location")["priority_score"].agg(["mean", "count"]).rename(
                    columns={"mean": "Avg Score", "count": "Leads"}
                ).sort_values("Avg Score", ascending=False)
                st.dataframe(leaderboard, use_container_width=True)

            elif view == "📈 Charts":
                c1, c2 = st.columns(2)
                with c1:
                    st.markdown("**Priority Distribution**")
                    st.bar_chart(df["priority_tier"].value_counts())
                with c2:
                    st.markdown("**Status Distribution**")
                    st.bar_chart(df["status"].value_counts())
                st.markdown("**Avg Priority by Location**")
                st.bar_chart(df.groupby("location")["priority_score"].mean().sort_values(ascending=False))
        else:
            st.info("No results yet — run the pipeline from the sidebar first.")

    # ---- TAB 3: Lead Deep-Dive (message preview, sentiment, translate) ----
    with admin_tab3:
        if os.path.exists(output_file):
            df = pd.read_csv(output_file)
            selected_name = st.selectbox("Select a lead", df["name"])
            lead_row = df[df["name"] == selected_name].iloc[0]

            d1, d2 = st.columns([1, 2])
            with d1:
                st.markdown(f"**Name:** {lead_row['name']}")
                st.markdown(f"**Age:** {lead_row['age']}")
                st.markdown(f"**Location:** {lead_row['location']}")
                st.markdown(f"**Digital Access:** {lead_row['digital_access']}")
                st.markdown(f"**Language:** {lead_row['language_preference']}")
                st.markdown(f"**Employment:** {lead_row['employment_status']}")
                st.markdown(f"**Interest:** {lead_row['interest_area']}")
                st.markdown(f"**Contact:** {lead_row['contact']}")

            with d2:
                tier_color = {"High Priority": "🔴", "Medium Priority": "🟡", "Low Priority": "🟢"}
                st.markdown(f"### {tier_color.get(lead_row['priority_tier'], '')} {lead_row['priority_tier']} — {lead_row['priority_score']}/100")
                st.progress(int(lead_row["priority_score"]) / 100)
                st.caption(lead_row["priority_reason"])
                st.markdown(f"**Status:** `{lead_row['status']}`")

                if pd.notna(lead_row["outreach_message"]) and lead_row["outreach_message"] != "":
                    st.markdown(f"""
                    <div class="email-mockup">
                        <div class="email-header">To: {lead_row['contact']}<br>Subject: Join Cloud Counselage's GPI Program!</div>
                        {lead_row['outreach_message']}
                    </div>
                    """, unsafe_allow_html=True)

                if pd.notna(lead_row["followup_message"]) and lead_row["followup_message"] != "":
                    with st.expander("🔄 Follow-up Message"):
                        st.write(lead_row["followup_message"])

            st.markdown("---")
            dd1, dd2 = st.columns(2)
            with dd1:
                st.markdown("**🧠 Test Sentiment on a Reply**")
                reply_text = st.text_area("Sample reply", "Yes I'm interested, tell me more!", key="sentiment_input")
                if st.button("Classify Reply"):
                    with st.spinner("Analyzing..."):
                        task = build_sentiment_task(reply_text)
                        crew = Crew(agents=[task.agent], tasks=[task], verbose=False)
                        result = str(crew.kickoff())
                    st.success(f"Detected: **{result.strip()}**")

            with dd2:
                st.markdown("**🌐 Translate Outreach Message**")
                language = st.selectbox("Language", ["Hindi", "Marathi", "Tamil", "Telugu", "Bengali"])
                if st.button("Translate") and pd.notna(lead_row["outreach_message"]):
                    with st.spinner(f"Translating to {language}..."):
                        task = build_translation_task(lead_row["outreach_message"], language)
                        crew = Crew(agents=[task.agent], tasks=[task], verbose=False)
                        translated = str(crew.kickoff())
                    st.success(translated)
        else:
            st.info("No results yet — run the pipeline from the sidebar first.")

    # ---- TAB 4: Export ----
    with admin_tab4:
        if os.path.exists(output_file):
            df = pd.read_csv(output_file)
            csv_data = df.to_csv(index=False).encode("utf-8")
            st.download_button("⬇️ Download CSV", data=csv_data,
                                file_name=f"gpi_outreach_results_{datetime.now().strftime('%Y%m%d')}.csv",
                                mime="text/csv", use_container_width=True)

            if st.button("📄 Generate PDF Summary Report"):
                pdf = FPDF()
                pdf.add_page()
                pdf.set_font("Arial", "B", 16)
                pdf.cell(0, 10, "GPI Outreach Pipeline - Summary Report", ln=True)
                pdf.set_font("Arial", "", 11)
                pdf.cell(0, 8, f"Generated: {datetime.now().strftime('%d %b %Y, %I:%M %p')}", ln=True)
                pdf.ln(5)
                pdf.cell(0, 8, f"Total Leads: {len(df)}", ln=True)
                pdf.cell(0, 8, f"High Priority: {(df['priority_tier']=='High Priority').sum()}", ln=True)
                pdf.cell(0, 8, f"Medium Priority: {(df['priority_tier']=='Medium Priority').sum()}", ln=True)
                pdf.cell(0, 8, f"Low Priority: {(df['priority_tier']=='Low Priority').sum()}", ln=True)
                pdf.cell(0, 8, f"Enrolled: {(df['status']=='Enrolled').sum()}", ln=True)
                pdf.ln(5)
                pdf.set_font("Arial", "B", 12)
                pdf.cell(0, 8, "Lead Details:", ln=True)
                pdf.set_font("Arial", "", 9)
                for _, row in df.iterrows():
                    line = f"{row['name']} | {row['location']} | {row['priority_tier']} ({row['priority_score']}) | {row['status']}"
                    pdf.multi_cell(0, 6, line)
                pdf.output("gpi_summary_report.pdf")
                with open("gpi_summary_report.pdf", "rb") as f:
                    st.download_button("⬇️ Download PDF", data=f, file_name="gpi_summary_report.pdf", mime="application/pdf")

            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info("No results yet — run the pipeline from the sidebar first.")