import streamlit as st
import pandas as pd
from pathlib import Path


from recommendation_engine import find_product_candidates
from patient_manager import create_patient_record, save_patient_record
from safety_checker import check_allergy_match
from interaction_checker import check_interactions
from clinical_workflow import run_clinical_workflow
from audit_logger import create_audit_event, append_audit_event


# --------------------------------------------------
# APPLICATION CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="AI Suspension Recommender",
    page_icon="💊",
    layout="wide"
)


# --------------------------------------------------
# DATA FILE PATHS
# --------------------------------------------------

FORMULARY_PATH = Path("data/formulary_template.csv")
INTERACTION_PATH = Path("data/interaction_template.csv")


# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

@st.cache_data
def load_formulary():
    if not FORMULARY_PATH.exists():
        return pd.DataFrame()

    return pd.read_csv(FORMULARY_PATH)


@st.cache_data
def load_interaction_database():
    if not INTERACTION_PATH.exists():
        return pd.DataFrame()

    return pd.read_csv(INTERACTION_PATH)


formulary = load_formulary()
interaction_database = load_interaction_database()


# --------------------------------------------------
# INITIALIZE SESSION STATE
# --------------------------------------------------

if "patients" not in st.session_state:
    st.session_state.patients = pd.DataFrame()

if "audit_events" not in st.session_state:
    st.session_state.audit_events = pd.DataFrame(
        columns=[
            "event_id",
            "timestamp_utc",
            "actor_role",
            "action",
            "patient_id",
            "details",
            "review_status"
        ]
    )


# --------------------------------------------------
# APPLICATION HEADER
# --------------------------------------------------

st.title("💊 AI Pharmaceutical Suspension Recommender")

st.caption("Clinical decision-support prototype")

st.sidebar.title("Navigation")


# --------------------------------------------------
# SIDEBAR NAVIGATION
# --------------------------------------------------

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
        "Audit Trail",
        "Settings"
    ]
)


# --------------------------------------------------
# 1. DASHBOARD
# --------------------------------------------------

if page == "Dashboard":

    st.header("Dashboard")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Registered Patients",
        len(st.session_state.patients)
    )

    col2.metric(
        "Formulary Records",
        len(formulary)
    )

    col3.metric(
        "Audit Events",
        len(st.session_state.audit_events)
    )

    st.info("Your application workspace is ready.")

    st.subheader("System Overview")

    st.write(
        "The pharmaceutical formulary, patient management, "
        "recommendation workflow, safety screening and "
        "prototype audit logging modules are connected."
    )


# --------------------------------------------------
# 2. PHARMACEUTICAL FORMULARY
# --------------------------------------------------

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
                    search,
                    case=False,
                    na=False
                )
            ).any(axis=1)

            results = formulary[mask]

        else:

            results = formulary

        st.write(f"Records found: {len(results)}")

        st.dataframe(
            results,
            use_container_width=True
        )


# --------------------------------------------------
# 3. PATIENT MANAGEMENT
# --------------------------------------------------

elif page == "Patient Management":

    st.header("Patient Management")

    st.warning(
        "Synthetic test records only. "
        "Do not enter real patient information."
    )

    st.subheader("Register a synthetic patient")

    with st.form("patient_registration_form"):

        patient_id = st.text_input("Patient ID")

        age_years = st.number_input(
            "Age (years)",
            min_value=0,
            max_value=120,
            value=18
        )

        weight_kg = st.number_input(
            "Weight (kg)",
            min_value=0.1,
            max_value=500.0,
            value=60.0
        )

        record_type = "Synthetic test record"

        allergies = st.text_area(
            "Allergies",
            placeholder="Enter synthetic test information"
        )

        clinical_notes = st.text_area(
            "Clinical notes",
            placeholder="Enter synthetic test information"
        )

        submitted = st.form_submit_button(
            "Register patient"
        )

        if submitted:

            try:

                record = create_patient_record(
                    patient_id,
                    age_years,
                    weight_kg,
                    record_type,
                    allergies,
                    clinical_notes
                )

                st.session_state.patients = save_patient_record(
                    record,
                    st.session_state.patients
                )

                # Record successful patient registration
                event = create_audit_event(
                    action="Patient registration",
                    patient_id=record["patient_id"],
                    details="Synthetic patient record created."
                )

                st.session_state.audit_events = append_audit_event(
                    st.session_state.audit_events,
                    event
                )

                st.success(
                    "Synthetic patient record created!"
                )

            except ValueError as error:

                st.error(str(error))

    st.divider()

    st.subheader("Registered patients")

    patients = st.session_state.patients

    if patients.empty:

        st.info(
            "No synthetic patient records registered yet."
        )

    else:

        st.dataframe(
            patients,
            use_container_width=True
        )

        st.metric(
            "Registered Patients",
            len(patients)
        )


# --------------------------------------------------
# 4. SUSPENSION RECOMMENDER
# --------------------------------------------------

elif page == "Suspension Recommender":

    st.header("Clinical Suspension Recommendation Workflow")

    st.warning(
        "Prototype only. Results are potential product candidates, "
        "not prescriptions or confirmed treatment recommendations."
    )

    patients = st.session_state.patients

    if patients.empty:

        st.info(
            "Register a synthetic patient before starting the workflow."
        )

    else:

        selected_id = st.selectbox(
            "Select synthetic patient",
            patients["patient_id"].tolist(),
            key="workflow_patient"
        )

        patient = patients[
            patients["patient_id"] == selected_id
        ].iloc[0].to_dict()

        indication = st.text_input(
            "Clinical indication",
            placeholder="Enter an indication matching the formulary"
        )

        current_ingredients_text = st.text_input(
            "Current active ingredients",
            placeholder="Ingredient A, Ingredient B"
        )

        current_ingredients = [
            item.strip()
            for item in current_ingredients_text.split(",")
            if item.strip()
        ]

        if st.button("Run clinical workflow"):

            if not indication.strip():

                st.error("Enter a clinical indication.")

            else:

                try:

                    result = run_clinical_workflow(
                        patient=patient,
                        indication=indication,
                        formulary=formulary,
                        interaction_database=interaction_database,
                        current_ingredients=current_ingredients
                    )

                    # Record recommendation request
                    event = create_audit_event(
                        action="Suspension recommendation request",
                        patient_id=patient.get("patient_id", ""),
                        details=f"Indication entered: {indication}",
                        review_status="Pending professional review"
                    )

                    st.session_state.audit_events = append_audit_event(
                        st.session_state.audit_events,
                        event
                    )

                    st.subheader("Workflow Results")

                    st.metric(
                        "Potential Candidates",
                        result["candidate_count"]
                    )

                    st.write(
                        "Patient ID:",
                        result["patient_id"]
                    )

                    if result["candidates"]:

                        for candidate in result["candidates"]:

                            with st.expander(
                                candidate["product_name"]
                            ):

                                st.write(
                                    "Active ingredient:",
                                    candidate["active_ingredient"]
                                )

                                st.write(
                                    "Allergy screening:",
                                    candidate["allergy_status"]
                                )

                                st.write(
                                    "Interaction records:",
                                    len(candidate["interaction_records"])
                                )

                                for interaction in candidate[
                                    "interaction_records"
                                ]:

                                    st.write(
                                        interaction["ingredient_a"],
                                        "+",
                                        interaction["ingredient_b"]
                                    )

                                    st.write(
                                        "Severity:",
                                        interaction["severity"]
                                    )

                                st.warning(
                                    candidate["review_status"]
                                )

                    else:

                        st.info(
                            "No verified product candidates matched "
                            "the supplied indication."
                        )

                    st.warning(
                        "Professional clinical review is required. "
                        "No prescription or dose has been generated."
                    )

                except ValueError as error:

                    st.error(str(error))


# --------------------------------------------------
# 5. SAFETY CHECKS
# --------------------------------------------------

elif page == "Safety Checks":

    st.header("Medication Safety Screening")

    st.warning(
        "Prototype only. Screening results do not establish "
        "that a medication or combination is safe."
    )

    patients = st.session_state.patients

    if patients.empty:

        st.info(
            "Register a synthetic patient before running safety checks."
        )

    else:

        selected_id = st.selectbox(
            "Select synthetic patient",
            patients["patient_id"].tolist(),
            key="safety_patient"
        )

        selected_patient = patients[
            patients["patient_id"] == selected_id
        ].iloc[0]

        st.subheader("Patient Information")

        st.write("Patient ID:", selected_id)

        st.write(
            "Recorded allergies:",
            selected_patient["allergies"] or "Not supplied"
        )

        # ALLERGY SCREENING
        st.divider()

        st.subheader("1. Allergy Screening")

        ingredient = st.text_input(
            "Active ingredient",
            key="allergy_ingredient"
        )

        if st.button("Run allergy screening"):

            if not ingredient.strip():

                st.error("Enter an active ingredient.")

            else:

                result = check_allergy_match(
                    selected_patient["allergies"],
                    ingredient
                )

                st.write("Status:", result["status"])

                st.write(result["message"])

        # INTERACTION SCREENING
        st.divider()

        st.subheader("2. Drug-Interaction Screening")

        medicines = st.text_area(
            "Enter active ingredients",
            placeholder="Ingredient A, Ingredient B, Ingredient C"
        )

        st.caption(
            "Enter ingredient names separated by commas. "
            "Use synthetic test information only."
        )

        if st.button("Check drug interactions"):

            ingredients = [
                item.strip()
                for item in medicines.split(",")
                if item.strip()
            ]

            if len(ingredients) < 2:

                st.error(
                    "Enter at least two active ingredients."
                )

            elif interaction_database.empty:

                st.warning(
                    "The interaction database is empty. "
                    "No interaction assessment can be made."
                )

            else:

                try:

                    results = check_interactions(
                        ingredients,
                        interaction_database
                    )

                    if results:

                        st.warning(
                            f"{len(results)} verified interaction "
                            "record(s) found."
                        )

                        for result in results:

                            with st.expander(
                                f"{result['ingredient_a']} + "
                                f"{result['ingredient_b']}"
                            ):

                                st.write(
                                    "Severity:",
                                    result["severity"]
                                )

                                st.write(
                                    "Clinical effect:",
                                    result["clinical_effect"]
                                )

                                st.write(
                                    "Management:",
                                    result["management"]
                                )

                                st.write(
                                    "Source:",
                                    result["source_reference"]
                                )

                    else:

                        st.info(
                            "No matching verified interaction records "
                            "were found. This does not establish safety."
                        )

                except ValueError as error:

                    st.error(str(error))


# --------------------------------------------------
# 6. AI ASSISTANT
# --------------------------------------------------

elif page == "AI Assistant":

    st.header("AI Clinical Assistant")

    st.info(
        "A verified pharmaceutical knowledge assistant "
        "will be implemented here."
    )


# --------------------------------------------------
# 7. REPORTS
# --------------------------------------------------

elif page == "Reports":

    st.header("Reports and Analytics")

    st.info(
        "Reporting features will be implemented here."
    )


# --------------------------------------------------
# 8. AUDIT TRAIL
# --------------------------------------------------

elif page == "Audit Trail":

    st.title("Audit Trail")

    st.caption(
        "Prototype activity log. Events are temporary "
        "and will disappear when the session resets."
    )

    audit_events = st.session_state.audit_events

    if audit_events.empty:

        st.info("No audit events recorded yet.")

    else:

        st.metric(
            "Total Events",
            len(audit_events)
        )

        st.dataframe(
            audit_events,
            use_container_width=True
        )

        csv_data = audit_events.to_csv(
            index=False
        )

        st.download_button(
            label="Download Audit Log",
            data=csv_data,
            file_name="audit_log.csv",
            mime="text/csv"
        )


# --------------------------------------------------
# 9. SETTINGS
# --------------------------------------------------

elif page == "Settings":

    st.header("Settings")

    st.info(
        "Application configuration will be implemented here."
    )


# --------------------------------------------------
# APPLICATION FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "Prototype only. Not for autonomous diagnosis, prescribing, "
    "or real patient treatment decisions."
)

from interaction_checker import check_interactions


def test_verified_interaction_is_detected():

    database = pd.DataFrame([{
        "ingredient_a": "ingredient_a",
        "ingredient_b": "ingredient_b",
        "severity": "Synthetic test severity",
        "clinical_effect": "Synthetic test effect",
        "management": "Professional review required",
        "source_reference": "SYNTHETIC-TEST",
        "verification_status": "verified"
    }])

    results = check_interactions(
        ["ingredient_a", "ingredient_b"],
        database
    )

    assert len(results) == 1
    assert results[0]["severity"] == "Synthetic test severity"


def test_unverified_interaction_is_ignored():

    database = pd.DataFrame([{
        "ingredient_a": "ingredient_a",
        "ingredient_b": "ingredient_b",
        "severity": "Synthetic test severity",
        "clinical_effect": "Synthetic test effect",
        "management": "Professional review required",
        "source_reference": "SYNTHETIC-TEST",
        "verification_status": "unverified"
    }])

    results = check_interactions(
        ["ingredient_a", "ingredient_b"],
        database
    )

    assert len(results) == 0

