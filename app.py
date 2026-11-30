
import streamlit as st
import pandas as pd
from pathlib import Path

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

def load_data():
    if FILE.exists():
        return pd.read_excel(FILE)
    return pd.DataFrame(columns=COLUMNS)

def save_data(df):
    df.to_excel(FILE, index=False)

st.title("Automotive Engineering - Part Master")
st.caption("Part Registration | Drawing Control | Engineering Database")

df = load_data()

# Dashboard metrics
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

tab1, tab2, tab3, tab4 = st.tabs([
    "Add Part",
    "Search Part",
    "Part Master",
    "Dashboard"
])

# 1. ADD PART
with tab1:
    st.subheader("Register New Component")

    with st.form("part_entry"):
        col1, col2 = st.columns(2)

        with col1:
            pn = st.text_input("Part Number")
            name = st.text_input("Part Name")
            vehicle = st.selectbox(
                "Vehicle Program",
                ["Punch", "Nexon", "Altroz", "Other"]
            )
            drawing = st.text_input("Drawing Number")
            revision = st.text_input("Revision", value="00")

        with col2:
            material = st.selectbox(
                "Material Specification",
                ["HDPE", "PA12", "PP", "Steel",
                 "FKM", "Nylon", "Other"]
            )
            category = st.selectbox(
                "Component Category",
                ["Fuel Tank", "Canister", "Fuel Line",
                 "Bracket", "Connector", "Other"]
            )
            status = st.selectbox(
                "Drawing Release Status",
                ["Draft", "Under Review", "Pending", "Released"]
            )
            remarks = st.text_area("Remarks")

        submit = st.form_submit_button("Save Part")

    if submit:
        if not pn.strip() or not name.strip():
            st.error("Part Number and Part Name are mandatory.")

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

            df = pd.concat([df, new_record], ignore_index=True)
            save_data(df)
            st.success("Part registered successfully!")

# 2. SEARCH PART
with tab2:
    st.subheader("Search Engineering Part")

    search = st.text_input(
        "Search by Part Number, Name or Drawing Number"
    )

    if search:
        mask = df[COLUMNS].astype(str).apply(
            lambda col: col.str.contains(
                search, case=False, na=False
            )
        ).any(axis=1)

        results = df[mask]

        if not results.empty:
            st.dataframe(results, use_container_width=True)
        else:
            st.warning("No matching part found.")

# 3. PART MASTER
with tab3:
    st.subheader("Complete Part Database")

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "Download Part Master Excel",
        data=FILE.read_bytes() if FILE.exists()
             else pd.DataFrame(columns=COLUMNS).to_csv(index=False),
        file_name="part_master.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

# 4. DASHBOARD
with tab4:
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
        st.info("Register parts to view dashboard statistics.")
