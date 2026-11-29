
import streamlit as st
import pandas as pd

from database.db import get_connection


# -----------------------------------------
# 1. ADD NEW ASSET
# -----------------------------------------

def add_asset(name, category, department, criticality, description):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO assets
        (asset_name, category, department, criticality, description)
        VALUES (?, ?, ?, ?, ?)
    """, (name, category, department, criticality, description))

    conn.commit()
    conn.close()


# -----------------------------------------
# 2. GET ALL ASSETS
# -----------------------------------------

def get_assets():

    conn = get_connection()

    df = pd.read_sql_query(
        "SELECT * FROM assets ORDER BY asset_id DESC",
        conn
    )

    conn.close()

    return df


# -----------------------------------------
# 3. UPDATE ASSET
# -----------------------------------------

def update_asset(asset_id, name, category, department,
                 criticality, description):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE assets
        SET asset_name = ?,
            category = ?,
            department = ?,
            criticality = ?,
            description = ?
        WHERE asset_id = ?
    """, (
        name,
        category,
        department,
        criticality,
        description,
        asset_id
    ))

    conn.commit()
    conn.close()


# -----------------------------------------
# 4. DELETE ASSET
# -----------------------------------------

def delete_asset(asset_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT COUNT(*) FROM risks WHERE asset_id = ?",
        (asset_id,)
    )

    linked_risks = cursor.fetchone()[0]

    if linked_risks > 0:
        conn.close()
        return False

    cursor.execute(
        "DELETE FROM assets WHERE asset_id = ?",
        (asset_id,)
    )

    conn.commit()
    conn.close()

    return True


# -----------------------------------------
# 5. ASSET MANAGEMENT PAGE
# -----------------------------------------

def asset_management_page():
    # -----------------------------------------
    # PAGE HEADER
    # -----------------------------------------

    st.markdown("""
    <div style="
        background: linear-gradient(120deg, #142B49, #1D4ED8);
        padding: 25px;
        border-radius: 14px;
        margin-bottom: 25px;
    ">
        <h1 style="color:white; margin:0;">
            💻 Asset Management
        </h1>
        <p style="color:#DBEAFE; margin-top:8px;">
            Register, monitor and manage institutional digital assets.
        </p>
    </div>
    """, unsafe_allow_html=True)

    # -----------------------------------------
    # FETCH ASSETS
    # -----------------------------------------

    assets = get_assets()

    if assets is None:
        st.error("Unable to retrieve assets.")
        return

    # -----------------------------------------
    # ASSET STATISTICS
    # -----------------------------------------

    total_assets = len(assets)

    critical_assets = (
        len(assets[assets["criticality"] == "Critical"])
        if total_assets else 0
    )

    high_assets = (
        len(assets[assets["criticality"] == "High"])
        if total_assets else 0
    )

    medium_assets = (
        len(assets[assets["criticality"] == "Medium"])
        if total_assets else 0
    )

    st.subheader("Asset Overview")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Assets", total_assets)
    c2.metric("Critical Assets", critical_assets)
    c3.metric("High Priority", high_assets)
    c4.metric("Medium Priority", medium_assets)

    st.divider()

    # -----------------------------------------
    # REGISTER NEW ASSET
    # -----------------------------------------

    st.subheader("➕ Register New Asset")

    with st.form("new_asset_form", clear_on_submit=True):

        col1, col2 = st.columns(2)

        with col1:

            name = st.text_input(
                "Asset Name",
                placeholder="Example: Student Database"
            )

            category = st.selectbox(
                "Asset Category",
                [
                    "Database",
                    "Web Application",
                    "Hardware",
                    "Network Infrastructure",
                    "Software",
                    "Other"
                ]
            )

            department = st.text_input(
                "Department",
                placeholder="Example: Administration"
            )

        with col2:

            criticality = st.selectbox(
                "Asset Criticality",
                ["Low", "Medium", "High", "Critical"]
            )

            description = st.text_area(
                "Asset Description",
                placeholder="Describe the asset and its purpose..."
            )

        submitted = st.form_submit_button(
            "Register Asset",
            use_container_width=True
        )

        if submitted:

            if not name.strip() or not department.strip():

                st.error(
                    "Please enter the asset name and department."
                )

            else:

                try:

                    add_asset(
                        name.strip(),
                        category,
                        department.strip(),
                        criticality,
                        description.strip()
                    )

                    st.success("Asset registered successfully!")
                    st.rerun()

                except Exception as error:

                    st.error(f"Unable to register asset: {error}")

    st.divider()

    # -----------------------------------------
    # ASSET INVENTORY
    # -----------------------------------------

    st.subheader("📋 Registered Asset Inventory")

    if assets.empty:

        st.info("No assets registered yet.")

    else:

        # SEARCH AND FILTERS

        search_col, category_col, criticality_col = st.columns(3)

        with search_col:

            search = st.text_input(
                "🔍 Search Assets",
                placeholder="Search by asset name..."
            )

        with category_col:

            categories = ["All"] + sorted(
                assets["category"].dropna().unique().tolist()
            )

            selected_category = st.selectbox(
                "Filter by Category",
                categories
            )

        with criticality_col:

            levels = ["All", "Critical", "High", "Medium", "Low"]

            selected_level = st.selectbox(
                "Filter by Criticality",
                levels
            )

        filtered_assets = assets.copy()

        if search:

            filtered_assets = filtered_assets[
                filtered_assets["asset_name"]
                .astype(str)
                .str.contains(search, case=False, na=False)
            ]

        if selected_category != "All":

            filtered_assets = filtered_assets[
                filtered_assets["category"] == selected_category
            ]

        if selected_level != "All":

            filtered_assets = filtered_assets[
                filtered_assets["criticality"] == selected_level
            ]

        st.caption(
            f"Showing {len(filtered_assets)} of {total_assets} assets"
        )

        st.dataframe(
            filtered_assets,
            use_container_width=True,
            hide_index=True
        )

        # DOWNLOAD INVENTORY

        st.download_button(
            "⬇️ Download Asset Inventory CSV",
            data=filtered_assets.to_csv(index=False).encode("utf-8"),
            file_name="CyberShield_Asset_Inventory.csv",
            mime="text/csv"
        )

    st.divider()

    # -----------------------------------------
    # UPDATE EXISTING ASSET
    # -----------------------------------------

    st.subheader("✏️ Update Asset Details")

    if assets.empty:

        st.info("Register an asset before updating.")

    else:

        asset_options = assets["asset_id"].tolist()

        selected_id = st.selectbox(
            "Select Asset to Update",
            asset_options,
            format_func=lambda x: (
                f"{assets.loc[assets['asset_id'] == x, 'asset_name'].iloc[0]} "
                f"(ID: {x})"
            ),
            key="update_asset_select"
        )

        selected_asset = assets[
            assets["asset_id"] == selected_id
        ].iloc[0]

        with st.form("update_asset_form"):

            col1, col2 = st.columns(2)

            with col1:

                edit_name = st.text_input(
                    "Asset Name",
                    value=str(selected_asset["asset_name"])
                )

                edit_category = st.text_input(
                    "Asset Category",
                    value=str(selected_asset["category"])
                )

                edit_department = st.text_input(
                    "Department",
                    value=str(selected_asset["department"])
                )

            with col2:

                criticality_options = [
                    "Low", "Medium", "High", "Critical"
                ]

                current_criticality = str(
                    selected_asset["criticality"]
                )

                edit_criticality = st.selectbox(
                    "Asset Criticality",
                    criticality_options,
                    index=(
                        criticality_options.index(current_criticality)
                        if current_criticality in criticality_options
                        else 0
                    )
                )

                edit_description = st.text_area(
                    "Asset Description",
                    value=str(selected_asset["description"] or "")
                )

            update_submitted = st.form_submit_button(
                "Save Asset Changes",
                use_container_width=True
            )

            if update_submitted:

                if not edit_name.strip() or not edit_department.strip():

                    st.error("Asset name and department are required.")

                else:

                    try:

                        update_asset(
                            selected_id,
                            edit_name.strip(),
                            edit_category.strip(),
                            edit_department.strip(),
                            edit_criticality,
                            edit_description.strip()
                        )

                        st.success("Asset updated successfully!")
                        st.rerun()

                    except Exception as error:

                        st.error(f"Unable to update asset: {error}")

    st.divider()

    # -----------------------------------------
    # DELETE ASSET
    # -----------------------------------------

    st.subheader("🗑️ Delete Asset")

    if assets.empty:

        st.info("There are no assets available to delete.")

    else:

        delete_id = st.selectbox(
            "Select Asset to Delete",
            assets["asset_id"].tolist(),
            format_func=lambda x: (
                f"{assets.loc[assets['asset_id'] == x, 'asset_name'].iloc[0]} "
                f"(ID: {x})"
            ),
            key="delete_asset_select"
        )

        st.warning(
            "Deleting an asset is permanent. Assets with associated "
            "risks cannot be deleted until those records are resolved."
        )

        confirm_delete = st.checkbox(
            "I confirm that I want to delete this asset."
        )

        if st.button(
            "Delete Selected Asset",
            type="primary",
            use_container_width=True
        ):

            if not confirm_delete:

                st.error("Please confirm before deleting.")

            else:

                try:

                    deleted = delete_asset(delete_id)

                    if deleted:

                        st.success("Asset deleted successfully!")
                        st.rerun()

                    else:

                        st.error(
                            "This asset has associated risks. "
                            "Resolve or remove those records before deleting it."
                        )

                except Exception as error:

                    st.error(f"Unable to delete asset: {error}")

    # -----------------------------------------
    # FOOTER
    # -----------------------------------------

    st.divider()

    st.caption(
        "CyberShield | Asset Management | "
        "SDG 4 – Quality Education"
    )
