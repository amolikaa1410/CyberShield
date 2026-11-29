
import streamlit as st
import pandas as pd


def analyze_logs(df, threshold):
    df.columns = df.columns.str.strip().str.lower()

    required_columns = ["timestamp", "username", "ip_address", "status"]

    missing = [col for col in required_columns if col not in df.columns]

    if missing:
        return None, f"Missing columns: {', '.join(missing)}"

    df["status"] = df["status"].astype(str).str.strip().str.lower()
    df["username"] = df["username"].astype(str).str.strip()
    df["ip_address"] = df["ip_address"].astype(str).str.strip()

    failed_values = ["failed", "failure", "denied", "unsuccessful"]

    failed_logs = df[df["status"].isin(failed_values)].copy()

    if failed_logs.empty:
        alerts = pd.DataFrame(
            columns=["IP Address", "Failed Attempts", "Alert"]
        )
    else:
        ip_counts = (
            failed_logs.groupby("ip_address")
            .size()
            .reset_index(name="Failed Attempts")
        )

        alerts = ip_counts[
            ip_counts["Failed Attempts"] >= threshold
        ].copy()

        alerts.rename(
            columns={"ip_address": "IP Address"},
            inplace=True
        )

        alerts["Alert"] = "Possible Brute Force Attack"

    return {
        "all_logs": df,
        "failed_logs": failed_logs,
        "alerts": alerts
    }, None


def log_analysis_page():
    st.title("Security Log Analysis")
    st.write(
        "Upload system login logs to identify suspicious activity "
        "and possible brute-force attacks."
    )

    st.divider()

    st.subheader("Upload Security Logs")

    st.info(
        "Upload a CSV file containing these columns: "
        "timestamp, username, ip_address, status."
    )

    uploaded_file = st.file_uploader(
        "Choose a CSV file",
        type=["csv"]
    )

    threshold = st.slider(
        "Failed login attempts threshold",
        min_value=2,
        max_value=20,
        value=5
    )

    if uploaded_file is None:
        st.warning("Please upload a CSV file to begin analysis.")

        sample_data = pd.DataFrame({
            "timestamp": [
                "2026-11-18 10:00:00",
                "2026-11-18 10:01:00",
                "2026-11-18 10:02:00",
                "2026-11-18 10:03:00",
                "2026-11-18 10:04:00",
                "2026-11-18 10:05:00"
            ],
            "username": [
                "admin", "admin", "admin",
                "admin", "admin", "user1"
            ],
            "ip_address": [
                "192.168.1.10",
                "192.168.1.10",
                "192.168.1.10",
                "192.168.1.10",
                "192.168.1.10",
                "192.168.1.20"
            ],
            "status": [
                "Failed", "Failed", "Failed",
                "Failed", "Failed", "Success"
            ]
        })

        st.download_button(
            "Download Sample Log CSV",
            data=sample_data.to_csv(index=False),
            file_name="sample_security_logs.csv",
            mime="text/csv"
        )

        return

    try:
        df = pd.read_csv(uploaded_file)

        results, error = analyze_logs(df, threshold)

        if error:
            st.error(error)
            return

        all_logs = results["all_logs"]
        failed_logs = results["failed_logs"]
        alerts = results["alerts"]

        total_logs = len(all_logs)
        failed_count = len(failed_logs)
        successful_count = total_logs - failed_count
        suspicious_count = len(alerts)

        st.divider()
        st.subheader("Security Analysis Dashboard")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Log Entries", total_logs)
        col2.metric("Successful Logins", successful_count)
        col3.metric("Failed Logins", failed_count)
        col4.metric("Suspicious IPs", suspicious_count)

        st.divider()
        st.subheader("Login Activity")

        activity = pd.DataFrame({
            "Login Type": ["Successful", "Failed"],
            "Count": [successful_count, failed_count]
        })

        st.bar_chart(
            activity.set_index("Login Type")
        )

        st.divider()
        st.subheader("Suspicious Activity Detection")

        if alerts.empty:
            st.success(
                "No IP addresses crossed the selected failed-login threshold."
            )
        else:
            st.error(
                f"{suspicious_count} suspicious IP address(es) detected!"
            )

            st.dataframe(
                alerts,
                use_container_width=True,
                hide_index=True
            )

        st.divider()
        st.subheader("Uploaded Security Logs")

        st.dataframe(
            all_logs,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "Download Analysis Report",
            data=alerts.to_csv(index=False),
            file_name="security_analysis_report.csv",
            mime="text/csv"
        )

    except Exception as e:
        st.error(f"Unable to analyze the uploaded file: {e}")
