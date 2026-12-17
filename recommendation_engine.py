import pandas as pd

REQUIRED_FIELDS = [
    "product_id",
    "product_name",
    "active_ingredient",
    "dosage_form",
    "concentration",
    "manufacturer",
    "approved_use",
    "source_reference",
    "verification_status"
]


def validate_formulary(formulary):
    """Check whether the formulary has the required columns."""

    missing = [
        field for field in REQUIRED_FIELDS
        if field not in formulary.columns
    ]

    if missing:
        raise ValueError(
            f"Missing formulary columns: {', '.join(missing)}"
        )

    return True


def get_verified_products(formulary):
    """Return only complete, verified formulary records."""

    validate_formulary(formulary)

    required_values = REQUIRED_FIELDS

    complete = formulary[required_values].notna().all(axis=1)

    non_empty = formulary[required_values].astype(str).apply(
        lambda column: column.str.strip().ne("")
    ).all(axis=1)

    verified = (
        formulary["verification_status"]
        .astype(str)
        .str.strip()
        .str.lower()
        .eq("verified")
    )

    return formulary[complete & non_empty & verified].copy()


def find_product_candidates(formulary, indication):
    """
    Find verified products with an exact approved-use match.

    This function retrieves candidates only.
    It does not diagnose, prescribe or calculate doses.
    """

    if not indication or not indication.strip():
        return pd.DataFrame()

    verified = get_verified_products(formulary)

    candidates = verified[
        verified["approved_use"].astype(str).str.strip().str.casefold()
        == indication.strip().casefold()
    ]

    return candidates.reset_index(drop=True)


def get_candidate_explanation(product):
    """Explain why a product appeared in the candidate list."""

    return (
        f"Approved-use match: {product['approved_use']}. "
        f"Evidence reference: {product['source_reference']}."
    )
