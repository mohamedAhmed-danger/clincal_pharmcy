"""Drug-Drug Interaction (DDI) checker."""
import json
from config import INTERACTIONS_FILE


def _load_interactions():
    try:
        with open(INTERACTIONS_FILE, "r") as f:
            data = json.load(f)
            return data.get("pairs", [])
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def check_interactions(drug_list: list) -> list:
    """
    Check for interactions among a list of drug names (generics or classes).

    Returns list of found interactions:
    [{drug_a, drug_b, severity, description}]
    """
    pairs = _load_interactions()
    found = []
    drug_lower = [d.lower().strip() for d in drug_list]

    for pair in pairs:
        a = pair["drug_a"].lower()
        b = pair["drug_b"].lower()

        # Check if both drugs in the pair appear in the patient's medication list
        a_present = any(a in d or d in a for d in drug_lower)
        b_present = any(b in d or d in b for d in drug_lower)

        if a_present and b_present:
            found.append({
                "drug_a": pair["drug_a"],
                "drug_b": pair["drug_b"],
                "severity": pair.get("severity", "unknown"),
                "description": pair.get("description", ""),
            })

    return found


def get_severity_color(severity: str) -> str:
    """Return color class for severity badge."""
    mapping = {
        "major": "danger",
        "moderate": "warning",
        "minor": "info",
    }
    return mapping.get(severity.lower(), "secondary")