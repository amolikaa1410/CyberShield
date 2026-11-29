
import streamlit as st
import pandas as pd
from database.db import get_connection


def get_risks():
    conn = get_connection()
    query = """
        SELECT risk_id, threat, vulnerability, risk_score, risk_level
        FROM risks
        ORDER BY risk_id DESC
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df


def get_treatments():
    conn = get_connection()
    query = """
        SELECT treatment_id, risk_id, recommendation, status, completion_date
        FROM treatments
        ORDER BY treatment_id DESC
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df


def mitigation_page():
    st.title("Risk Mitigation")
    st.write("Manage and track actions taken to reduce identified cyber risks.")

    risks = get_risks()

    if risks.empty:
        st.info("No risks found. Add a risk in the Risk Assessment module first.")
        return

    st.subheader("Assign a Mitigation Plan")

    risk_options = {
        f"Risk {row['risk_id']} - {row['threat']} ({row['risk_level']})": row['risk_id']
        for _, row in risks.iterrows()
    }

    selected_label = st.selectbox(
        "Select a risk",
        list(risk_options.keys())
    )
    selected_risk_id = risk_options[selected_label]

    selected_risk = risks[risks["risk_id"] == selected_risk_id].iloc[0]

    st.write("**Threat:**", selected_risk["threat"])
    st.write("**Vulnerability:**", selected_risk["vulnerability"])
    st.write("**Risk Score:**", selected_risk["risk_score"])
    st.write("**Risk Level:**", selected_risk["risk_level"])

    recommendations = [
        "Implement strong password policies and multi-factor authentication.",
        "Install security patches and update software regularly.",
        "Configure firewalls and intrusion detection systems.",
        "Provide cybersecurity awareness training to employees.",
        "Perform regular data backups and test recovery procedures.",
        "Restrict access using role-based access control.",
        "Encrypt sensitive data during storage and transmission.",
        "Conduct regular vulnerability assessments and security audits."
    ]

    recommendation = st.selectbox(
        "Choose a mitigation recommendation",
        recommendations
    )

    if st.button("Assign Mitigation Plan"):
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO treatments (risk_id, recommendation, status)
            VALUES (?, ?, ?)
            """,
            (selected_risk_id, recommendation, "Pending")
        )

        conn.commit()
        conn.close()

        st.success("Mitigation plan assigned successfully!")
        st.rerun()

    st.divider()
    st.subheader("Existing Mitigation Plans")

    treatments = get_treatments()

    if treatments.empty:
        st.info("No mitigation plans have been assigned yet.")
        return

    st.dataframe(treatments, use_container_width=True)

    st.subheader("Update Mitigation Status")

    treatment_options = {
        f"Treatment {row['treatment_id']} - Risk {row['risk_id']}": row['treatment_id']
        for _, row in treatments.iterrows()
    }

    selected_treatment_label = st.selectbox(
        "Select a mitigation plan",
        list(treatment_options.keys())
    )

    selected_treatment_id = treatment_options[selected_treatment_label]

    new_status = st.selectbox(
        "Update status",
        ["Pending", "In Progress", "Completed"]
    )

    if st.button("Update Status"):
        conn = get_connection()
        cursor = conn.cursor()

        if new_status == "Completed":
            cursor.execute(
                """
                UPDATE treatments
                SET status = ?, completion_date = CURRENT_DATE
                WHERE treatment_id = ?
                """,
                (new_status, selected_treatment_id)
            )
        else:
            cursor.execute(
                """
                UPDATE treatments
                SET status = ?
                WHERE treatment_id = ?
                """,
                (new_status, selected_treatment_id)
            )

        conn.commit()
        conn.close()

        st.success("Mitigation status updated!")
        st.rerun()
