"""Creatinine Clearance calculation using Cockcroft-Gault formula."""


def calculate_crcl(age: int, weight: float, serum_creatinine: float, sex: str) -> float:
    """
    Cockcroft-Gault formula:
        CrCl = ((140 - age) * weight) / (72 * serum_creatinine)
        Multiply by 0.85 for females.

    Args:
        age: Patient age in years
        weight: Body weight in kg
        serum_creatinine: Serum creatinine in mg/dL
        sex: 'male' or 'female'

    Returns:
        CrCl in mL/min, rounded to 2 decimals.
    """
    if serum_creatinine <= 0:
        raise ValueError("Serum creatinine must be > 0")
    if age <= 0 or weight <= 0:
        raise ValueError("Age and weight must be positive")

    crcl = ((140 - age) * weight) / (72 * serum_creatinine)
    if sex.lower() == "female":
        crcl *= 0.85

    return round(crcl, 2)


def get_renal_category(crcl: float) -> str:
    """
    Classify CrCl into renal function category.

    Returns one of: 'Normal', 'Mild impairment', 'Moderate impairment', 'Severe impairment'
    """
    if crcl >= 90:
        return "Normal"
    elif crcl >= 60:
        return "Mild impairment"
    elif crcl >= 30:
        return "Moderate impairment"
    else:
        return "Severe impairment"


def get_category_color(category: str) -> str:
    """Return Bootstrap-style badge color for renal category."""
    mapping = {
        "Normal": "success",
        "Mild impairment": "warning",
        "Moderate impairment": "danger",
        "Severe impairment": "dark",
    }
    return mapping.get(category, "secondary")