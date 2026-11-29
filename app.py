
import streamlit as st

from database.db import (
    initialize_database,
    create_default_admin,
    get_connection
)

from modules.authentication import login_page
from modules.asset_management import asset_management_page
from modules.risk_assessment import risk_assessment_page
from modules.mitigation import mitigation_page
from modules.log_analysis import log_analysis_page
from modules.analytics import analytics_page
from modules.report_generation import report_generation_page
from modules.dashboard import dashboard_page


st.set_page_config(
    page_title="CyberShield",
    page_icon="🛡️",
    layout="wide"
)

# -----------------------------------------
# CYBERSHIELD - PROFESSIONAL UI THEME
# -----------------------------------------

st.markdown("""
<style>

/* Main application background */
.stApp {
    background-color: #0B1220;
    color: #E5EAF3;
}

/* Main content area */
.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background-color: #111C30;
    border-right: 1px solid #263B59;
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] p {
    color: #E5EAF3;
}

/* Main headings */
h1, h2, h3 {
    color: #F1F5F9 !important;
    font-weight: 650 !important;
}

/* Paragraphs and labels */
p, label, span {
    color: #CBD5E1;
}

/* Metric cards */
[data-testid="stMetric"] {
    background-color: #16243A;
    border: 1px solid #263B59;
    padding: 20px;
    border-radius: 12px;
}

/* Metric values */
[data-testid="stMetricValue"] {
    color: #60A5FA;
    font-weight: 700;
}

/* Buttons */
.stButton > button {
    background-color: #2563EB;
    color: white !important;
    border: none;
    border-radius: 8px;
    padding: 10px 20px;
    font-weight: 600;
    transition: 0.2s;
}

.stButton > button:hover {
    background-color: #1D4ED8;
    border: 1px solid #60A5FA;
    color: white !important;
}

/* Input fields */
.stTextInput input,
.stTextArea textarea,
.stSelectbox div[data-baseweb="select"] {
    background-color: #17263D;
    color: white;
    border-radius: 8px;
}

/* Dataframes */
[data-testid="stDataFrame"] {
    border: 1px solid #263B59;
    border-radius: 10px;
}

/* Dividers */
hr {
    border-color: #263B59;
}

/* Success messages */
[data-testid="stAlert"] {
    border-radius: 10px;
}

/* Download buttons */
.stDownloadButton > button {
    background-color: #172F50;
    color: #93C5FD !important;
    border: 1px solid #3B82F6;
    border-radius: 8px;
}

/* Sidebar radio options */
[data-testid="stSidebar"] .stRadio label {
    color: #CBD5E1;
}

/* Links */
a {
    color: #60A5FA !important;
}

</style>
""", unsafe_allow_html=True)


# Initialise database
initialize_database()
create_default_admin()


# Check login
if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False


if not st.session_state["logged_in"]:

    login_page()

else:

    # Sidebar navigation
    st.sidebar.title("🛡️ CyberShield")

    st.sidebar.caption(
        "Cyber Risk Management System"
    )

    st.sidebar.divider()

    
    page = st.sidebar.radio(
        "Navigation",
    [
        "Dashboard",
        "Asset Management",
        "Risk Assessment",
        "Risk Mitigation",
        "Security Log Analysis",
        "Risk Analytics",
        "PDF Reports"
    ],
        key="main_navigation"
)


    st.sidebar.divider()

    st.sidebar.write(
        f"Logged in as: {st.session_state['username']}"
    )

    if st.sidebar.button("Logout"):
        st.session_state["logged_in"] = False
        st.session_state.pop("username", None)
        st.session_state.pop("role", None)
        st.rerun()

    # Dashboard page
    # Dashboard page
    if page == "Dashboard":

        dashboard_page()

    # Asset Management page
    elif page == "Asset Management":
        asset_management_page()
    elif page == "Risk Assessment":
        risk_assessment_page()  
    elif page == "Risk Mitigation":
        mitigation_page()
    elif page == "Security Log Analysis":
        log_analysis_page()
    elif page == "Risk Analytics":
        analytics_page()
    elif page == "PDF Reports":
        report_generation_page()