import streamlit as st

st.title("About this dashboard")
st.write(
    "Built in Module 17 of Python Lab for PPC. Data logic lives in `dashboard_lib.py` "
    "(tested with pytest); this app only draws the interface."
)
st.markdown("- **Overview** – KPIs vs the previous period and daily trends\n"
            "- **Campaigns** – sortable table with ROAS colour scale and Excel download\n"
            "- **Search terms** – triage with adjustable rules")
