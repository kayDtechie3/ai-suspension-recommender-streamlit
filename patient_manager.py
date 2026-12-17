import pandas as pd


PATIENT_FIELDS = [
    "patient_id",
    "age_years",
    "weight_kg",
    "record_type",
    "allergies",
    "clinical_notes",
    "review_status"
]


def create_patient_record(
    patient_id,
    age_years,
    weight_kg,
    record_type,
    allergies,
    clinical_notes
):
    """Create a basic synthetic patient record."""

    if not patient_id.strip():
        raise ValueError("Patient ID is required.")

    if age_years < 0 or age_years > 120:
        raise ValueError("Age must be between 0 and 120.")

    if weight_kg <= 0 or weight_kg > 500:
        raise ValueError("Weight must be greater than 0 and at most 500 kg.")

    if record_type not in ["Synthetic test record"]:
        raise ValueError("Only synthetic test records are supported.")

    return {
        "patient_id": patient_id.strip(),
        "age_years": age_years,
        "weight_kg": weight_kg,
        "record_type": record_type,
        "allergies": allergies.strip(),
        "clinical_notes": clinical_notes.strip(),
        "review_status": "Pending professional review"
    }


def save_patient_record(record, records=None):
    """Add a patient record to an in-memory DataFrame."""

    if records is None:
        records = pd.DataFrame(columns=PATIENT_FIELDS)

    if record["patient_id"] in records.get(
        "patient_id", pd.Series(dtype=str)
    ).values:
        raise ValueError("This patient ID already exists.")

    return pd.concat(
        [records, pd.DataFrame([record])],
        ignore_index=True
    )
