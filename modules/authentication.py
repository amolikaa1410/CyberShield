
import streamlit as st
import bcrypt

from database.db import get_connection


def verify_login(username, password):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT password_hash, role FROM users WHERE username = ?",
        (username,)
    )

    user = cursor.fetchone()
    conn.close()

    if user:
        stored_hash = user[0].encode("utf-8")

        if bcrypt.checkpw(
            password.encode("utf-8"),
            stored_hash
        ):
            return user[1]

    return None


def login_page():

    st.title("🛡️ CyberShield")
    st.subheader("Secure Login Portal")

    st.write("Cyber Risk Management System")

    with st.form("login_form"):

        username = st.text_input("Username")

        password = st.text_input(
            "Password",
            type="password"
        )

        submitted = st.form_submit_button(
            "Login",
            use_container_width=True
        )

        if submitted:

            role = verify_login(username, password)

            if role:
                st.session_state["logged_in"] = True
                st.session_state["username"] = username
                st.session_state["role"] = role

                st.rerun()

            else:
                st.error("Invalid username or password")
