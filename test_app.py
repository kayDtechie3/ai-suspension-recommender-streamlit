import pandas as pd

from audit_logger import create_audit_event, append_audit_event

def test_audit_event_creation():

    event = create_audit_event(
        action="Patient registration",
        patient_id="TEST003",
        details="Synthetic test event"
    )

    assert event["action"] == "Patient registration"
    assert event["patient_id"] == "TEST003"
    assert event["event_id"]
    assert event["timestamp_utc"]


def test_audit_event_append():

    event = create_audit_event(
        action="Recommendation request",
        patient_id="TEST004",
        details="Synthetic test event"
    )

    events = append_audit_event(
        pd.DataFrame(),
        event
    )

    assert len(events) == 1
    assert events.iloc[0]["action"] == "Recommendation request"


from recommendation_engine import (
    validate_formulary,
    get_verified_products,
    find_product_candidates
)

from patient_manager import (
    create_patient_record,
    save_patient_record
)

from safety_checker import check_allergy_match


def test_formulary_validation():

    formulary = pd.DataFrame(columns=[
        "product_id",
        "product_name",
        "active_ingredient",
        "dosage_form",
        "concentration",
        "manufacturer",
        "approved_use",
        "source_reference",
        "verification_status"
    ])

    assert validate_formulary(formulary) is True


def test_empty_formulary_returns_no_candidates():

    formulary = pd.DataFrame(columns=[
        "product_id",
        "product_name",
        "active_ingredient",
        "dosage_form",
        "concentration",
        "manufacturer",
        "approved_use",
        "source_reference",
        "verification_status"
    ])

    result = find_product_candidates(
        formulary,
        "Synthetic test indication"
    )

    assert result.empty


def test_patient_record_creation():

    patient = create_patient_record(
        patient_id="TEST001",
        age_years=25,
        weight_kg=60,
        record_type="Synthetic test record",
        allergies="",
        clinical_notes="Automated test"
    )

    assert patient["patient_id"] == "TEST001"


def test_duplicate_patient_rejected():

    patient = create_patient_record(
        patient_id="TEST002",
        age_years=30,
        weight_kg=70,
        record_type="Synthetic test record",
        allergies="",
        clinical_notes=""
    )

    records = save_patient_record(
        patient,
        pd.DataFrame()
    )

    try:
        save_patient_record(patient, records)
        assert False, "Duplicate patient should be rejected."

    except ValueError:
        assert True


def test_exact_allergy_match_flagged():

    result = check_allergy_match(
        patient_allergies="amoxicillin",
        active_ingredient="amoxicillin"
    )

    assert result["status"] == "POTENTIAL_ALLERGY_MATCH"


def test_no_exact_allergy_match_is_not_declared_safe():

    result = check_allergy_match(
        patient_allergies="amoxicillin",
        active_ingredient="paracetamol"
    )

    assert result["status"] == "NO_EXACT_MATCH"
    assert "does not establish" in result["message"]
