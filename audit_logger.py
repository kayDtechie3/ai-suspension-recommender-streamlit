from datetime import datetime, timezone
from uuid import uuid4

import pandas as pd


AUDIT_COLUMNS = [
    "event_id",
    "timestamp_utc",
    "actor_role",
    "action",
    "patient_id",
    "details",
    "review_status"
]


def create_audit_event(
    action,
    patient_id="",
    details="",
    actor_role="Prototype user",
    review_status="Recorded"
):
    """Create an audit event for the prototype."""

    return {
        "event_id": str(uuid4()),
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "actor_role": actor_role,
        "action": action,
        "patient_id": patient_id,
        "details": details,
        "review_status": review_status
    }


def append_audit_event(events, event):
    """Append an event to an in-memory audit DataFrame."""

    if events is None:
        events = pd.DataFrame(columns=AUDIT_COLUMNS)

    new_event = pd.DataFrame([event], columns=AUDIT_COLUMNS)

    return pd.concat(
        [events, new_event],
        ignore_index=True
    )
