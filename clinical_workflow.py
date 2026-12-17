import pandas as pd

from recommendation_engine import find_product_candidates
from safety_checker import check_allergy_match
from interaction_checker import check_interactions


def run_clinical_workflow(
    patient,
    indication,
    formulary,
    interaction_database,
    current_ingredients=None
):
    """
    Retrieve potential formulary candidates and perform
    preliminary screening.

    This workflow does not prescribe or establish suitability.
    """

    if not patient:
        raise ValueError("Patient information is required.")

    if not indication or not indication.strip():
        raise ValueError("A clinical indication is required.")

    if current_ingredients is None:
        current_ingredients = []

    candidates = find_product_candidates(
        formulary,
        indication
    )

    results = []

    for _, product in candidates.iterrows():

        allergy_result = check_allergy_match(
            patient.get("allergies", ""),
            product["active_ingredient"]
        )

        interaction_results = []

        if not interaction_database.empty:
            ingredients = current_ingredients + [
                product["active_ingredient"]
            ]

            interaction_results = check_interactions(
                ingredients,
                interaction_database
            )

        results.append({
            "product_id": product["product_id"],
            "product_name": product["product_name"],
            "active_ingredient": product["active_ingredient"],
            "allergy_status": allergy_result["status"],
            "interaction_records": interaction_results,
            "review_status": "Pending professional review"
        })

    return {
        "patient_id": patient.get("patient_id"),
        "indication": indication,
        "candidate_count": len(results),
        "candidates": results,
        "clinical_decision": "Professional review required"
    }
