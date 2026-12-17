import streamlit as st
import pandas as pd
from pathlib import Path
from recommendation_engine import find_product_candidates
from patient_manager import create_patient_record, save_patient_record
from safety_checker import check_allergy_match
from interaction_checker import check_interactions
from clinical_workflow import run_clinical_workflow
from audit_logger import create_audit_event, append_audit_event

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
INTERACTION_PATH = Path("data/interaction_template.csv")


@st.cache_data
def load_interaction_database():
    if not INTERACTION_PATH.exists():
        return pd.DataFrame()

    return pd.read_csv(INTERACTION_PATH)


interaction_database = load_interaction_database()
if "patients" not in st.session_state:
    st.session_state.patients = pd.DataFrame()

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
        "Audit Trail",
        "Settings"
    ]
)

if page == "Dashboard":
    st.header("Dashboard")

    col1, col2, col3 = st.columns(3)

    col1.metric(
    "Registered Patients",
    len(st.session_state.patients)
)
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

    st.warning(
        "Synthetic test records only. Do not enter real patient information."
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

        submitted = st.form_submit_button("Register patient")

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
                    event = create_audit_event(
                    action="Patient registration",
                    patient_id=record["patient_id"],
                    details="Synthetic patient record created."
)

st.session_state.audit_events = append_audit_event(
    st.session_state.audit_events,
    event
)
                    if "audit_events" not in st.session_state:
                    st.session_state.audit_events = pd.DataFrame()
                )

                st.success("Synthetic patient record created!")

            except ValueError as error:
                st.error(str(error))

    st.divider()

    st.subheader("Registered patients")

    patients = st.session_state.patients

    if patients.empty:
        st.info("No synthetic patient records registered yet.")
    else:
        st.dataframe(patients, use_container_width=True)
        st.metric("Registered patients", len(patients))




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

                    st.subheader("Workflow results")

                    st.metric(
                        "Potential candidates",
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

                                for interaction in candidate["interaction_records"]:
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


    st.subheader("Search verified pharmaceutical products")

    indication = st.text_input(
        "Enter an exact approved indication",
        placeholder="Enter an indication from the verified formulary"
    )

    if st.button("Find product candidates"):
        if not indication.strip():
            st.error("Please enter an indication.")
        else:
            try:
                candidates = find_product_candidates(
                    formulary,
                    indication
                )

                if candidates.empty:
                    st.warning(
                        "No verified products matched this exact indication."
                    )
                else:
                    st.success(
                        f"{len(candidates)} verified candidate(s) found."
                    )

                    for _, product in candidates.iterrows():
                        with st.expander(product["product_name"]):
                            st.write(
                                "**Active ingredient:**",
                                product["active_ingredient"]
                            )

                            st.write(
                                "**Dosage form:**",
                                product["dosage_form"]
                            )

                            st.write(
                                "**Concentration:**",
                                product["concentration"]
                            )

                            st.write(
                                "**Manufacturer:**",
                                product["manufacturer"]
                            )

                            st.write(
                                "**Approved use:**",
                                product["approved_use"]
                            )

                            st.write(
                                "**Evidence reference:**",
                                product["source_reference"]
                            )

                            st.caption(
                                "Candidate retrieval only. "
                                "Clinical suitability requires professional review."
                            )

            except ValueError as error:
                st.error(str(error))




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
        patient_ids = patients["patient_id"].tolist()

        selected_id = st.selectbox(
            "Select synthetic patient",
            patient_ids
        )

        selected_patient = patients[
            patients["patient_id"] == selected_id
        ].iloc[0]

        st.subheader("Patient information")
        st.write("Patient ID:", selected_id)
        st.write(
            "Recorded allergies:",
            selected_patient["allergies"] or "Not supplied"
        )

        # Allergy screening
        st.divider()
        st.subheader("1. Allergy screening")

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

        # Drug interaction screening
        st.divider()
        st.subheader("2. Drug-interaction screening")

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
                        st.error(
                            f"{len(results)} verified interaction "
                            "record(s) found."
                        )

                        for result in results:
                            with st.expander(
                                f"{result['ingredient_a']} + "
                                f"{result['ingredient_b']}"
                            ):
                                st.write(
                                    "**Severity:**",
                                    result["severity"]
                                )
                                st.write(
                                    "**Clinical effect:**",
                                    result["clinical_effect"]
                                )
                                st.write(
                                    "**Management:**",
                                    result["management"]
                                )
                                st.write(
                                    "**Source:**",
                                    result["source_reference"]
                                )
                    else:
                        st.info(
                            "No matching verified interaction records "
                            "were found. This does not establish safety."
                        )

                except ValueError as error:
                    st.error(str(error))


    patients = st.session_state.patients

    if patients.empty:
        st.info(
            "Register a synthetic patient in Patient Management "
            "before performing a screening test."
        )

    else:
        patient_ids = patients["patient_id"].tolist()

        selected_id = st.selectbox(
            "Select synthetic patient",
            patient_ids
        )

        selected_patient = patients[
            patients["patient_id"] == selected_id
        ].iloc[0]

        st.subheader("Patient information")
        st.write("Patient ID:", selected_patient["patient_id"])
        st.write("Recorded allergies:", selected_patient["allergies"] or "Not supplied")

        ingredient = st.text_input(
            "Active ingredient to screen",
            placeholder="Enter an ingredient name"
        )

        if st.button("Run preliminary allergy screening"):
            if not ingredient.strip():
                st.error("Enter an active ingredient.")
            else:
                result = check_allergy_match(
                    selected_patient["allergies"],
                    ingredient
                )

                if result["status"] == "POTENTIAL_ALLERGY_MATCH":
                    st.error(result["status"])
                elif result["status"] == "NO_EXACT_MATCH":
                    st.info(result["status"])
                else:
                    st.warning(result["status"])

                st.write(result["message"])

elif page == "AI Assistant":
    st.header("AI Clinical Assistant")
    st.info("A verified pharmaceutical knowledge assistant will be implemented here.")

elif page == "Reports":
    st.header("Reports and Analytics")
    st.info("Reporting features will be implemented here.")

elif page == "Audit Trail":
    st.title("Audit Trail")

    st.caption(
        "Prototype activity log. Events are temporary "
        "and will disappear when the session resets."
    )

    if st.session_state.audit_events.empty:
        st.info("No audit events recorded yet.")

    else:
        st.metric(
            "Total Events",
            len(st.session_state.audit_events)
        )

        st.dataframe(
            st.session_state.audit_events,
            use_container_width=True
        )

        csv_data = st.session_state.audit_events.to_csv(
            index=False
        )

        st.download_button(
            label="Download Audit Log",
            data=csv_data,
            file_name="audit_log.csv",
            mime="text/csv"
        )

elif page == "Settings":
    st.header("Settings")
    st.info("Application configuration will be implemented here.")

st.divider()
st.caption(
    "Prototype only. Not for autonomous diagnosis, prescribing, "
    "or real patient treatment decisions."
)
