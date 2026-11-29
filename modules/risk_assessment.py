
import streamlit as st
import pandas as pd
from database.db import get_connection


# ==========================================
# RISK SCORING
# ==========================================

def calculate_risk(likelihood, impact):
    score = likelihood * impact

    if score <= 6:
        level = "Low"
    elif score <= 14:
        level = "Medium"
    else:
        level = "High"

    return score, level


# ==========================================
# GET ASSETS
# ==========================================

def get_assets():
    conn = get_connection()

    df = pd.read_sql_query(
        "SELECT asset_id, asset_name FROM assets ORDER BY asset_name",
        conn
    )

    conn.close()
    return df


# ==========================================
# ADD RISK
# ==========================================

def add_risk(asset_id, threat, vulnerability, likelihood, impact):

    score, level = calculate_risk(likelihood, impact)

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO risks
        (asset_id, threat, vulnerability, likelihood,
         impact, risk_score, risk_level, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        asset_id,
        threat,
        vulnerability,
        likelihood,
        impact,
        score,
        level,
        "Open"
    ))

    conn.commit()
    conn.close()

    return score, level


# ==========================================
# GET RISK REGISTER
# ==========================================

def get_risks():

    conn = get_connection()

    df = pd.read_sql_query("""
        SELECT
            r.risk_id,
            a.asset_name,
            r.threat,
            r.vulnerability,
            r.likelihood,
            r.impact,
            r.risk_score,
            r.risk_level,
            r.status
        FROM risks r
        LEFT JOIN assets a
        ON r.asset_id = a.asset_id
        ORDER BY r.risk_id DESC
    """, conn)

    conn.close()
    return df


# ==========================================
# RISK ASSESSMENT PAGE
# ==========================================

def risk_assessment_page():

    st.markdown("""
    <div style="
        background: linear-gradient(120deg, #142B49, #1D4ED8);
        padding: 25px;
        border-radius: 14px;
        margin-bottom: 25px;
    ">
        <h1 style="color:white; margin:0;">
            🛡️ Risk Assessment
        </h1>
        <p style="color:#DBEAFE; margin-top:8px;">
            Identify, evaluate and monitor cybersecurity risks
            across your institution.
        </p>
    </div>
    """, unsafe_allow_html=True)

    # Fetch existing assets
    assets = get_assets()

    if assets.empty:
        st.warning(
            "No assets registered. Please add assets "
            "through Asset Management first."
        )
        return

    # ======================================
    # NEW RISK ASSESSMENT
    # ======================================

    st.subheader("➕ Conduct New Risk Assessment")

    with st.form("risk_assessment_form"):

        asset_options = {
            f"{row['asset_name']} (ID: {row['asset_id']})":
            int(row['asset_id'])
            for _, row in assets.iterrows()
        }

        selected_asset = st.selectbox(
            "Select Asset",
            list(asset_options.keys())
        )

        threat = st.selectbox(
            "Identify Threat",
            [
                "Malware Infection",
                "Data Breach",
                "Unauthorised Access",
                "Phishing Attack",
                "Ransomware Attack",
                "Denial of Service",
                "Insider Threat",
                "Hardware Failure",
                "Other"
            ]
        )

        vulnerability = st.selectbox(
            "Identify Vulnerability",
            [
                "Weak Passwords",
                "Outdated Software",
                "Unencrypted Data",
                "Missing Security Updates",
                "Poor Access Control",
                "Lack of Backup",
                "Misconfigured Firewall",
                "Insufficient Monitoring",
                "Other"
            ]
        )

        st.markdown("### Risk Evaluation")

        likelihood = st.slider(
            "Likelihood (1 = Very Low, 5 = Very High)",
            min_value=1,
            max_value=5,
            value=3
        )

        impact = st.slider(
            "Impact (1 = Very Low, 5 = Very High)",
            min_value=1,
            max_value=5,
            value=3
        )

        score, level = calculate_risk(likelihood, impact)

        st.info(
            f"Calculated Risk Score: {score}/25 | "
            f"Classification: {level}"
        )

        submitted = st.form_submit_button(
            "Submit Risk Assessment",
            use_container_width=True
        )

        if submitted:

            asset_id = asset_options[selected_asset]

            try:
                score, level = add_risk(
                    asset_id,
                    threat,
                    vulnerability,
                    likelihood,
                    impact
                )

                st.session_state["latest_risk"] = {
                    "asset": selected_asset,
                    "score": score,
                    "level": level
                }

                st.success("Risk assessment saved successfully!")
                st.rerun()

            except Exception as e:
                st.error(f"Unable to save risk: {e}")

    # ======================================
    # LATEST RISK RESULT
    # ======================================

    if "latest_risk" in st.session_state:

        latest = st.session_state["latest_risk"]

        st.divider()
        st.subheader("Latest Risk Assessment Result")

        st.write(f"**Asset:** {latest['asset']}")

        col1, col2 = st.columns(2)

        col1.metric(
            "Calculated Risk Score",
            f"{latest['score']}/25"
        )

        col2.metric(
            "Risk Classification",
            latest["level"]
        )

        if latest["level"] == "High":
            st.error("High risk identified. Immediate action required.")

        elif latest["level"] == "Medium":
            st.warning("Medium risk identified. Review security controls.")

        else:
            st.success("Low risk identified.")

    # ======================================
    # RISK REGISTER
    # ======================================

    st.divider()
    st.subheader("📋 Risk Register")

    risks = get_risks()

    if risks.empty:

        st.info("No risks have been identified yet.")

    else:

        total_risks = len(risks)

        high_risks = len(
            risks[risks["risk_level"] == "High"]
        )

        medium_risks = len(
            risks[risks["risk_level"] == "Medium"]
        )

        low_risks = len(
            risks[risks["risk_level"] == "Low"]
        )

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Risks", total_risks)
        col2.metric("High Risks", high_risks)
        col3.metric("Medium Risks", medium_risks)
        col4.metric("Low Risks", low_risks)

        st.dataframe(
            risks,
            use_container_width=True,
            hide_index=True
        )

        # ==================================
        # HIGH PRIORITY RISKS
        # ==================================

        st.divider()
        st.subheader("🚨 High Priority Risks")

        high_priority = risks[
            risks["risk_level"] == "High"
        ]

        if high_priority.empty:
            st.success("No high-priority risks identified.")
        else:
            st.dataframe(
                high_priority,
                use_container_width=True,
                hide_index=True
            )

        # ==================================
        # DOWNLOAD RISK REGISTER
        # ==================================

        st.divider()
        st.subheader("Export Risk Register")

        csv = risks.to_csv(index=False).encode("utf-8")

        st.download_button(
            label="📥 Download Risk Register CSV",
            data=csv,
            file_name="CyberShield_Risk_Register.csv",
            mime="text/csv"
        )
