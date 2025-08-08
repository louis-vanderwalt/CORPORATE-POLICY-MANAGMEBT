from typing import Dict, List

STATES = [
    "Draft",
    "Under Review",
    "Approval Pending",
    "Approved (Signed)",
    "Published",
    "Distributed",
    "Training Assigned",
    "Compliance Attested",
    "Active",
    "Review Due",
    "Retired / Archived",
]

# Allowed transitions map
TRANSITIONS: Dict[str, List[str]] = {
    "Draft": ["Under Review"],
    "Under Review": ["Approval Pending", "Draft"],
    "Approval Pending": ["Approved (Signed)", "Draft"],
    "Approved (Signed)": ["Published"],
    "Published": ["Distributed", "Review Due"],
    "Distributed": ["Training Assigned"],
    "Training Assigned": ["Compliance Attested"],
    "Compliance Attested": ["Active"],
    "Active": ["Review Due", "Retired / Archived"],
    "Review Due": ["Under Review", "Retired / Archived"],
    "Retired / Archived": [],
}


def can_transition(current: str, target: str) -> bool:
    return target in TRANSITIONS.get(current, [])