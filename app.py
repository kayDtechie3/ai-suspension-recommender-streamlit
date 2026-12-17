import streamlit as st
import pandas as pd
from pathlib import Path

st.set_page_config(
    page_title="AI Suspension Recommender",
    page_icon="💊",
    layout="wide"
)

FORMULARY_PATH = Path("data/formulary_template.csv")

@st.cache_data
def load_formulary():
    if not FORMULARY_PATH.exists():
        return pd.DataFrame()

    return pd.read_csv(FORMULARY_PATH)

formulary = load_formulary()

st.title("💊 AI Pharmaceutical Suspension Recommender")
st.caption("Clinical decision-support prototype")

st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Select a module",
    [
        "Dashboard",
        "Patient Management",
        "Pharmaceutical Formulary",
        "Suspension Recommender",
        "Safety Checks",
        "AI Assistant",
        "Reports",
        "Settings"
    ]
)

if page == "Dashboard":
    st.header("Dashboard")

    col1, col2, col3 = st.columns(3)

    col1.metric("Formulary Records", len(formulary))
    col2.metric("Verified Products", 0)
    col3.metric("Recommendations", 0)

    st.info("Your application workspace is ready.")

    st.subheader("System Overview")
    st.write(
        "The pharmaceutical formulary is now connected. "
        "Additional modules will be developed in subsequent steps."
    )

elif page == "Pharmaceutical Formulary":
    st.header("Pharmaceutical Formulary")

    if formulary.empty:
        st.info(
            "The formulary is currently empty. "
            "Add reviewed product records before using this module."
        )
    else:
        search = st.text_input("Search products")

        if search:
            mask = formulary.astype(str).apply(
                lambda column: column.str.contains(
                    search, case=False, na=False
                )
            ).any(axis=1)
            results = formulary[mask]
        else:
            results = formulary

        st.write(f"Records found: {len(results)}")
        st.dataframe(results, use_container_width=True)

elif page == "Patient Management":
    st.header("Patient Management")
    st.info("Patient registration will be implemented here.")

elif page == "Suspension Recommender":
    st.header("Suspension Recommender")
    st.warning(
        "Recommendation functionality is not enabled yet. "
        "Clinical rules and validation must be implemented first."
    )

elif page == "Safety Checks":
    st.header("Medication Safety Checks")
    st.info("Allergy, contraindication and interaction checks will be implemented here.")

elif page == "AI Assistant":
    st.header("AI Clinical Assistant")
    st.info("A verified pharmaceutical knowledge assistant will be implemented here.")

elif page == "Reports":
    st.header("Reports and Analytics")
    st.info("Reporting features will be implemented here.")

elif page == "Settings":
    st.header("Settings")
    st.info("Application configuration will be implemented here.")

st.divider()
st.caption(
    "Prototype only. Not for autonomous diagnosis, prescribing, "
    "or real patient treatment decisions."
)
