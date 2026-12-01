
import streamlit as st
import pandas as pd
from pathlib import Path
from io import BytesIO
import hmac

st.set_page_config(
    page_title="Automotive Part Master",
    layout="wide"
)

FILE = Path("part_master_v2.xlsx")

COLUMNS = [
    "Part Number",
    "Part Name",
    "Vehicle Program",
    "Drawing Number",
    "Revision",
    "Material Specification",
    "Category",
    "Release Status",
    "Remarks"
]

VEHICLES = ["Punch", "Nexon", "Altroz", "Other"]
MATERIALS = ["HDPE", "PA12", "PP", "Steel", "FKM", "Nylon", "Other"]
CATEGORIES = [
    "Fuel Tank", "Fuel Cap", "Filler Hose", "Breather Hose", "Fuel Delivery Module", "Gasket", "Delivery Line - Tank to UB", "Delivery Line - UB to Rail", "Vapour Line - Tank to Canister",
    "Canister", "Vapour Line - PV to IM",
    "Bracket Assy", "Purge Circuit","Purge Valve", "Other"
]
STATUSES = ["Draft", "Under Review", "Pending", "Released"]


# -----------------------------
# DATABASE FUNCTIONS
# -----------------------------

def load_data():
    if FILE.exists():
        df = pd.read_excel(FILE)

        for col in COLUMNS:
            if col not in df.columns:
                df[col] = ""

        return df[COLUMNS]

    return pd.DataFrame(columns=COLUMNS)


def save_data(df):
    df.to_excel(FILE, index=False)


def option_index(options, value):
    return options.index(value) if value in options else 0


# -----------------------------
# ADMIN LOGIN
# -----------------------------

if "admin" not in st.session_state:
    st.session_state.admin = False

admin_password = st.secrets.get("ADMIN_PASSWORD", "")

st.title("Automotive Engineering - Part Master")
st.caption("Part Registration | Drawing Control | Engineering Database")

# Public users can search without logging in.
# Administrator login gives additional permissions.

if not st.session_state.admin:

    with st.expander("Administrator Login"):

        with st.form("admin_login"):

            password = st.text_input(
                "Administrator Password",
                type="password"
            )

            login = st.form_submit_button("Login")

            if login:
                if admin_password and hmac.compare_digest(
                    password, admin_password
                ):
                    st.session_state.admin = True
                    st.rerun()
                else:
                    st.error("Incorrect administrator password.")

else:

    col1, col2 = st.columns([4, 1])

    with col1:
        st.success("Administrator Mode - Full Access")

    with col2:
        if st.button("Logout"):
            st.session_state.admin = False
            st.rerun()


# -----------------------------
# LOAD DATABASE
# -----------------------------

df = load_data()

# -----------------------------
# DASHBOARD METRICS
# -----------------------------

c1, c2, c3 = st.columns(3)

c1.metric("Total Parts", len(df))

released = (
    (df["Release Status"] == "Released").sum()
    if not df.empty else 0
)

c2.metric("Released Drawings", released)

pending = (
    (df["Release Status"] == "Pending").sum()
    if not df.empty else 0
)

c3.metric("Pending Drawings", pending)

st.divider()


# -----------------------------
# USER ACCESS: SEARCH ONLY
# ADMIN ACCESS: FULL ACCESS
# -----------------------------

if st.session_state.admin:

    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "Add Part",
        "Search Part",
        "Part Master",
        "Edit / Delete",
        "Dashboard"
    ])

else:

    st.info("Viewer Mode - Search access only")

    tab2 = st.container()


# =====================================================
# 1. ADD PART - ADMIN ONLY
# =====================================================

if st.session_state.admin:

    with tab1:

        st.subheader("Register New Component")

        with st.form("part_entry"):

            col1, col2 = st.columns(2)

            with col1:

                pn = st.text_input("Part Number")
                name = st.text_input("Part Name")

                vehicle = st.selectbox(
                    "Vehicle Program",
                    VEHICLES
                )

                drawing = st.text_input("Drawing Number")
                revision = st.text_input("Revision", value="00")

            with col2:

                material = st.selectbox(
                    "Material Specification",
                    MATERIALS
                )

                category = st.selectbox(
                    "Component Category",
                    CATEGORIES
                )

                status = st.selectbox(
                    "Drawing Release Status",
                    STATUSES
                )

                remarks = st.text_area("Remarks")

            submit = st.form_submit_button("Save Part")

        if submit:

            if not pn.strip() or not name.strip():

                st.error(
                    "Part Number and Part Name are mandatory."
                )

            elif df["Part Number"].astype(str).str.strip().str.upper().eq(
                pn.strip().upper()
            ).any():

                st.warning("Part Number already exists.")

            else:

                new_record = pd.DataFrame([{
                    "Part Number": pn.strip(),
                    "Part Name": name.strip(),
                    "Vehicle Program": vehicle,
                    "Drawing Number": drawing.strip(),
                    "Revision": revision.strip(),
                    "Material Specification": material,
                    "Category": category,
                    "Release Status": status,
                    "Remarks": remarks
                }])

                df = pd.concat(
                    [df, new_record],
                    ignore_index=True
                )

                save_data(df)

                st.success("Part registered successfully!")
                st.rerun()


# =====================================================
# 2. SEARCH PART - EVERYONE
# =====================================================

with tab2:

    st.subheader("Search Engineering Part")

    search = st.text_input(
        "Search by Part Number, Name or Drawing Number"
    )

    if search:

        mask = df[COLUMNS].astype(str).apply(
            lambda col: col.str.contains(
                search,
                case=False,
                na=False,
                regex=False
            )
        ).any(axis=1)

        results = df[mask]

        if not results.empty:

            st.success(
                f"{len(results)} matching record(s) found."
            )

            st.dataframe(
                results,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.warning("No matching part found.")


# =====================================================
# 3. PART MASTER - ADMIN ONLY
# =====================================================

if st.session_state.admin:

    with tab3:

        st.subheader("Complete Part Database")

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        output = BytesIO()

        with pd.ExcelWriter(
            output,
            engine="openpyxl"
        ) as writer:

            df.to_excel(
                writer,
                index=False,
                sheet_name="Part Master"
            )

        st.download_button(
            "Download Part Master Excel",
            data=output.getvalue(),
            file_name="part_master.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )


# =====================================================
# 4. EDIT / DELETE - ADMIN ONLY
# =====================================================

if st.session_state.admin:

    with tab4:

        st.subheader("Edit Existing Part")

        if df.empty:

            st.info("No parts available.")

        else:

            part_list = df["Part Number"].astype(str).tolist()

            selected_part = st.selectbox(
                "Select Part Number to Edit",
                part_list
            )

            record = df[
                df["Part Number"].astype(str) == selected_part
            ].iloc[0]

            with st.form("edit_part_form"):

                col1, col2 = st.columns(2)

                with col1:

                    new_pn = st.text_input(
                        "Part Number",
                        value=str(record["Part Number"])
                    )

                    new_name = st.text_input(
                        "Part Name",
                        value=str(record["Part Name"])
                    )

                    new_vehicle = st.selectbox(
                        "Vehicle Program",
                        VEHICLES,
                        index=option_index(
                            VEHICLES, record["Vehicle Program"]
                        )
                    )

                    new_drawing = st.text_input(
                        "Drawing Number",
                        value=str(record["Drawing Number"])
                    )

                    new_revision = st.text_input(
                        "Revision",
                        value=str(record["Revision"])
                    )

                with col2:

                    new_material = st.selectbox(
                        "Material Specification",
                        MATERIALS,
                        index=option_index(
                            MATERIALS, record["Material Specification"]
                        )
                    )

                    new_category = st.selectbox(
                        "Component Category",
                        CATEGORIES,
                        index=option_index(
                            CATEGORIES, record["Category"]
                        )
                    )

                    new_status = st.selectbox(
                        "Drawing Release Status",
                        STATUSES,
                        index=option_index(
                            STATUSES, record["Release Status"]
                        )
                    )

                    new_remarks = st.text_area(
                        "Remarks",
                        value=str(record["Remarks"])
                    )

                update = st.form_submit_button("Update Part")

            if update:

                duplicate = (
                    df["Part Number"].astype(str).str.strip().str.upper()
                    .eq(new_pn.strip().upper())
                    & (
                        df["Part Number"].astype(str)
                        != selected_part
                    )
                ).any()

                if not new_pn.strip() or not new_name.strip():

                    st.error(
                        "Part Number and Part Name are mandatory."
                    )

                elif duplicate:

                    st.error("Another part already uses this Part Number.")

                else:

                    idx = df.index[
                        df["Part Number"].astype(str) == selected_part
                    ][0]

                    df.loc[idx, COLUMNS] = [
                        new_pn.strip(),
                        new_name.strip(),
                        new_vehicle,
                        new_drawing.strip(),
                        new_revision.strip(),
                        new_material,
                        new_category,
                        new_status,
                        new_remarks
                    ]

                    save_data(df)

                    st.success("Part updated successfully!")
                    st.rerun()

            st.divider()

            st.subheader("Delete Part")

            confirm_delete = st.checkbox(
                f"I confirm deletion of {selected_part}"
            )

            if st.button(
                "Delete Selected Part",
                type="primary",
                disabled=not confirm_delete
            ):

                df = df[
                    df["Part Number"].astype(str) != selected_part
                ]

                save_data(df)

                st.success("Part deleted successfully!")
                st.rerun()


# =====================================================
# 5. DASHBOARD - ADMIN ONLY
# =====================================================

if st.session_state.admin:

    with tab5:

        st.subheader("Engineering Dashboard")

        if not df.empty:

            st.write("Parts by Vehicle Program")

            st.bar_chart(
                df["Vehicle Program"].value_counts()
            )

            st.write("Drawing Release Status")

            st.bar_chart(
                df["Release Status"].value_counts()
            )

            st.write("Component Category")

            st.bar_chart(
                df["Category"].value_counts()
            )

        else:

            st.info(
                "Register parts to view dashboard statistics."
            )

