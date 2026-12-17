import pandas as pd
from itertools import combinations

REQUIRED_COLUMNS = [
    "ingredient_a",
    "ingredient_b",
    "severity",
    "clinical_effect",
    "management",
    "source_reference",
    "verification_status"
]


def validate_interaction_database(database):
    missing = [
        column for column in REQUIRED_COLUMNS
        if column not in database.columns
    ]

    if missing:
        raise ValueError(
            f"Missing interaction database columns: {missing}"
        )

    return True


def check_interactions(ingredients, database):
    """
    Check ingredient pairs against a verified interaction database.

    This function does not independently determine whether a
    combination is clinically safe.
    """

    validate_interaction_database(database)

    normalized = {
        str(item).strip().casefold()
        for item in ingredients
        if str(item).strip()
    }

    if len(normalized) < 2:
        return []

    verified = database[
        database["verification_status"]
        .astype(str)
        .str.strip()
        .str.casefold()
        .eq("verified")
    ]

    results = []

    for ingredient_a, ingredient_b in combinations(
        sorted(normalized), 2
    ):
        for _, interaction in verified.iterrows():

            pair = {
                str(interaction["ingredient_a"]).strip().casefold(),
                str(interaction["ingredient_b"]).strip().casefold()
            }

            if pair == {ingredient_a, ingredient_b}:
                results.append({
                    "ingredient_a": ingredient_a,
                    "ingredient_b": ingredient_b,
                    "severity": interaction["severity"],
                    "clinical_effect": interaction["clinical_effect"],
                    "management": interaction["management"],
                    "source_reference": interaction["source_reference"]
                })

    return results
