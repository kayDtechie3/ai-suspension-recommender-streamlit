def normalize_ingredient(value):
    """Normalize text for basic exact-name comparison."""
    return str(value).strip().casefold()


def check_allergy_match(patient_allergies, active_ingredient):
    """
    Flag exact-name matches between recorded allergies
    and a product's active ingredient.

    This is a preliminary screening aid, not a complete
    allergy assessment or clinical safety determination.
    """

    if not patient_allergies or not active_ingredient:
        return {
            "status": "REVIEW_REQUIRED",
            "message": "Allergy information is incomplete."
        }

    allergies = {
        normalize_ingredient(item)
        for item in patient_allergies.split(",")
        if item.strip()
    }

    ingredient = normalize_ingredient(active_ingredient)

    if not allergies:
        return {
            "status": "REVIEW_REQUIRED",
            "message": "No allergy information was supplied."
        }

    if ingredient in allergies:
        return {
            "status": "POTENTIAL_ALLERGY_MATCH",
            "message": (
                "The active ingredient matches a recorded allergy. "
                "Do not proceed without qualified clinical review."
            )
        }

    return {
        "status": "NO_EXACT_MATCH",
        "message": (
            "No exact-name match was detected. "
            "This does not establish that the product is safe."
        )
    }
