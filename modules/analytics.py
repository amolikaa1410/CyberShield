
import streamlit as st
import pandas as pd
from database.db import get_connection


def load_data():
    conn = get_connection()

    assets = pd.read_sql_query(
        "SELECT * FROM assets",
        conn
    )

    risks = pd.read_sql_query(
        "SELECT * FROM risks",
        conn
    )

    treatments = pd.read_sql_query(
        "SELECT * FROM treatments",
        conn
    )

    conn.close()

    return assets, risks, treatments


def analytics_page():
    st.title("Risk Analytics Dashboard")
    st.write(
        "Analyze cybersecurity risks, asset exposure, "
        "and mitigation progress across your organization."
    )

    st.divider()

    try:
        assets, risks, treatments = load_data()

        # Main metrics
        total_assets = len(assets)
        total_risks = len(risks)

        high_risks = 0
        medium_risks = 0
        low_risks = 0

        if not risks.empty and "risk_level" in risks.columns:
            levels = risks["risk_level"].astype(str).str.lower()
            high_risks = (levels == "high").sum()
            medium_risks = (levels == "medium").sum()
            low_risks = (levels == "low").sum()

        completed = 0
        pending = 0
        in_progress = 0

        if not treatments.empty and "status" in treatments.columns:
            statuses = treatments["status"].astype(str).str.lower()
            completed = (statuses == "completed").sum()
            pending = (statuses == "pending").sum()
            in_progress = (statuses == "in progress").sum()

        total_treatments = len(treatments)

        completion_rate = (
            (completed / total_treatments) * 100
            if total_treatments > 0 else 0
        )

        st.subheader("Overall Security Overview")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Assets", total_assets)
        col2.metric("Total Risks", total_risks)
        col3.metric("High Risks", high_risks)
        col4.metric("Mitigation Completed", f"{completion_rate:.1f}%")

        st.divider()

        # Risk distribution
        st.subheader("Risk Distribution")

        if total_risks > 0:
            risk_distribution = pd.DataFrame({
                "Risk Level": ["High", "Medium", "Low"],
                "Number of Risks": [
                    high_risks,
                    medium_risks,
                    low_risks
                ]
            })

            col1, col2 = st.columns(2)

            with col1:
                st.write("**Risk Level Breakdown**")
                st.bar_chart(
                    risk_distribution.set_index("Risk Level")
                )

            with col2:
                st.write("**Risk Distribution Details**")
                st.dataframe(
                    risk_distribution,
                    use_container_width=True,
                    hide_index=True
                )
        else:
            st.info("No risk records available yet.")

        st.divider()

        # Risk score analysis
        st.subheader("Risk Score Analysis")

        if not risks.empty and "risk_score" in risks.columns:
            score_data = risks.copy()
            score_data["risk_score"] = pd.to_numeric(
                score_data["risk_score"],
                errors="coerce"
            )
            score_data = score_data.dropna(
                subset=["risk_score"]
            )

            if not score_data.empty:
                st.bar_chart(
                    score_data.set_index("risk_id")["risk_score"]
                )

                st.write(
                    f"**Average Risk Score:** "
                    f"{score_data['risk_score'].mean():.2f}"
                )
                st.write(
                    f"**Maximum Risk Score:** "
                    f"{score_data['risk_score'].max():.0f}"
                )
            else:
                st.info("No valid risk scores available.")
        else:
            st.info("Risk score information is not available.")

        st.divider()

        # Asset analysis
        st.subheader("Asset Analysis")

        if not assets.empty and "category" in assets.columns:
            category_counts = (
                assets["category"]
                .fillna("Unspecified")
                .value_counts()
                .reset_index()
            )

            category_counts.columns = [
                "Asset Category",
                "Number of Assets"
            ]

            st.bar_chart(
                category_counts.set_index("Asset Category")
            )
        else:
            st.info("No asset category information available.")

        st.divider()

        # Mitigation analysis
        st.subheader("Risk Mitigation Progress")

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Plans", total_treatments)
        col2.metric("Completed", completed)
        col3.metric("Pending", pending)

        if total_treatments > 0:
            st.progress(
                min(completion_rate / 100, 1.0),
                text=f"{completion_rate:.1f}% of mitigation plans completed"
            )

            status_data = pd.DataFrame({
                "Status": ["Completed", "In Progress", "Pending"],
                "Number of Plans": [
                    completed,
                    in_progress,
                    pending
                ]
            })

            st.bar_chart(
                status_data.set_index("Status")
            )
        else:
            st.info("No mitigation plans have been assigned yet.")

        st.divider()

        # Risk records
        st.subheader("Detailed Risk Records")

        if not risks.empty:
            st.dataframe(
                risks,
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No risk records to display.")

        # Export
        st.divider()
        st.subheader("Export Analytics")

        csv_data = risks.to_csv(index=False)

        st.download_button(
            "Download Risk Analytics CSV",
            data=csv_data,
            file_name="cybershield_risk_analytics.csv",
            mime="text/csv"
        )

        st.success("Risk analytics generated successfully.")

    except Exception as e:
        st.error(f"Unable to generate analytics: {e}")
