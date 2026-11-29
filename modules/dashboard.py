
import streamlit as st
import pandas as pd

from database.db import get_connection


def dashboard_page():

    # ---------------------------------
    # FETCH DATABASE DATA
    # ---------------------------------

    conn = get_connection()

    assets = pd.read_sql_query(
        "SELECT * FROM assets",
        conn
    )

    risks = pd.read_sql_query("""
        SELECT
            r.risk_id,
            a.asset_name,
            r.threat,
            r.vulnerability,
            r.risk_score,
            r.risk_level,
            r.status
        FROM risks r
        LEFT JOIN assets a
        ON r.asset_id = a.asset_id
        ORDER BY r.risk_id DESC
    """, conn)

    try:
        treatments = pd.read_sql_query(
            "SELECT * FROM treatments",
            conn
        )
    except Exception:
        treatments = pd.DataFrame()

    conn.close()

    # Normalise risk labels
    if not risks.empty:
        risks["risk_level"] = (
            risks["risk_level"].astype(str).str.strip().str.title()
        )

    # ---------------------------------
    # WELCOME SECTION
    # ---------------------------------

    st.markdown(
        """
        <div style="
            background: linear-gradient(120deg, #142B49, #1D4ED8);
            padding: 28px;
            border-radius: 14px;
            margin-bottom: 24px;
            border: 1px solid #315B91;
        ">
            <h1 style="color:white; margin:0;">
                🛡️ CyberShield Dashboard
            </h1>
            <p style="color:#DBEAFE; margin-top:10px;">
                Your institution's cybersecurity command centre.
                Monitor assets, assess risks and strengthen
                digital learning security.
            </p>
            <p style="color:#BFDBFE; margin-bottom:0;">
                SDG 4 – Quality Education | Safer Digital Learning
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    # ---------------------------------
    # SECURITY METRICS
    # ---------------------------------

    total_assets = len(assets)
    total_risks = len(risks)

    high = (
        len(risks[risks["risk_level"] == "High"])
        if not risks.empty else 0
    )

    medium = (
        len(risks[risks["risk_level"] == "Medium"])
        if not risks.empty else 0
    )

    low = (
        len(risks[risks["risk_level"] == "Low"])
        if not risks.empty else 0
    )

    completed = (
        len(
            treatments[
                treatments["status"].astype(str).str.strip().str.title()
                == "Completed"
            ]
        )
        if not treatments.empty else 0
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Assets",
        total_assets,
        help="Total registered institutional digital assets"
    )

    col2.metric(
        "Identified Risks",
        total_risks,
        help="Total cybersecurity risks recorded"
    )

    col3.metric(
        "High Priority Risks",
        high,
        help="Risks requiring priority attention"
    )

    col4.metric(
        "Completed Treatments",
        completed,
        help="Mitigation actions marked completed"
    )

    st.divider()

    # ---------------------------------
    # RISK DISTRIBUTION
    # ---------------------------------

    st.subheader("📊 Cybersecurity Risk Overview")

    left, right = st.columns(2)

    with left:

        st.markdown("**Risk Level Distribution**")

        if total_risks:

            risk_chart = pd.DataFrame({
                "Risk Level": ["High", "Medium", "Low"],
                "Number of Risks": [high, medium, low]
            })

            st.bar_chart(
                risk_chart.set_index("Risk Level")
            )

        else:
            st.info("No risk assessments available yet.")

    with right:

        st.markdown("**Risk Summary**")

        st.markdown(
            f"""
            <div style="
                background:#16243A;
                border:1px solid #263B59;
                padding:18px;
                border-radius:12px;
                margin-bottom:10px;
            ">
                <h3 style="color:#F87171;">{high} High Risks</h3>
                <p>Require immediate review and suitable controls.</p>
            </div>
            <div style="
                background:#16243A;
                border:1px solid #263B59;
                padding:18px;
                border-radius:12px;
                margin-bottom:10px;
            ">
                <h3 style="color:#FBBF24;">{medium} Medium Risks</h3>
                <p>Require planned corrective action and monitoring.</p>
            </div>
            <div style="
                background:#16243A;
                border:1px solid #263B59;
                padding:18px;
                border-radius:12px;
            ">
                <h3 style="color:#4ADE80;">{low} Low Risks</h3>
                <p>Require routine monitoring and review.</p>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.divider()

    # ---------------------------------
    # RECENT RISKS
    # ---------------------------------

    st.subheader("🚨 Recent Identified Risks")

    if risks.empty:

        st.info("No cybersecurity risks have been recorded.")

    else:

        recent = risks.head(5)

        st.dataframe(
            recent[
                [
                    "risk_id",
                    "asset_name",
                    "threat",
                    "risk_score",
                    "risk_level"
                ]
            ],
            use_container_width=True,
            hide_index=True
        )

    st.divider()

    # ---------------------------------
    # MITIGATION PROGRESS
    # ---------------------------------

    st.subheader("🛡️ Mitigation Progress")

    if treatments.empty:

        st.info("No mitigation treatments assigned yet.")

    else:

        statuses = (
            treatments["status"]
            .astype(str)
            .str.strip()
            .str.title()
        )

        total_treatments = len(treatments)

        pending = int((statuses == "Pending").sum())
        in_progress = int((statuses == "In Progress").sum())

        progress = completed / total_treatments

        c1, c2, c3 = st.columns(3)

        c1.metric("Pending", pending)
        c2.metric("In Progress", in_progress)
        c3.metric("Completed", completed)

        st.progress(progress)

        st.caption(
            f"{completed} of {total_treatments} mitigation "
            "treatments completed."
        )

    st.divider()

    # ---------------------------------
    # SECURITY STATUS
    # ---------------------------------

    st.subheader("Institutional Security Status")

    if high > 0:

        st.error(
            f"{high} high-priority risk(s) require attention. "
            "Review the Risk Assessment and Risk Mitigation modules."
        )

    elif total_risks > 0:

        st.success(
            "No high-priority risks are currently recorded. "
            "Continue routine security monitoring."
        )

    else:

        st.info(
            "No risk assessments have been recorded yet. "
            "Begin by registering assets and assessing their risks."
        )

    st.caption(
        "CyberShield | Cyber Risk Management System | "
        "SDG 4 – Quality Education"
    )
