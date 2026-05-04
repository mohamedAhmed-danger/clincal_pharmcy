"""Dose adjustment recommendations based on CrCl and EDA dose rules."""
import json
from config import DOSE_RULES_FILE
from core.crcl import get_renal_category


def _load_rules():
    try:
        with open(DOSE_RULES_FILE, "r") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


# Built-in class-level guidance for common drug classes from the CSV
CLASS_GUIDANCE = {
    "ACE inhibitor": {
        "Normal":             "Standard dose. Monitor potassium and renal function.",
        "Mild impairment":    "Standard dose. Monitor potassium and serum creatinine.",
        "Moderate impairment":"Reduce dose by 25–50%. Monitor closely for hyperkalemia.",
        "Severe impairment":  "Use with extreme caution. Start at lowest dose. Risk of hyperkalemia and acute kidney injury.",
    },
    "ARB": {
        "Normal":             "Standard dose.",
        "Mild impairment":    "Standard dose. Monitor renal function.",
        "Moderate impairment":"Reduce dose by 25–50%. Monitor potassium.",
        "Severe impairment":  "Use with caution. Titrate carefully. Risk of hyperkalemia.",
    },
    "Beta-blocker": {
        "Normal":             "Standard dose.",
        "Mild impairment":    "Standard dose. No adjustment usually needed.",
        "Moderate impairment":"Some agents (atenolol, sotalol) require dose reduction — CrCl-based adjustment.",
        "Severe impairment":  "Atenolol/sotalol: significant dose reduction required. Prefer hepatically cleared agents.",
    },
    "Calcium channel blocker": {
        "Normal":             "Standard dose.",
        "Mild impairment":    "Standard dose.",
        "Moderate impairment":"Standard dose. No renal adjustment usually needed.",
        "Severe impairment":  "Standard dose. Monitor for peripheral edema.",
    },
    "Diuretic": {
        "Normal":             "Standard dose.",
        "Mild impairment":    "Thiazides may be less effective. Loop diuretics preferred.",
        "Moderate impairment":"Thiazides ineffective (CrCl <30). Use loop diuretics (furosemide). Higher doses may be needed.",
        "Severe impairment":  "Thiazides contraindicated. High-dose loop diuretics required. Monitor electrolytes.",
    },
    "Insulin": {
        "Normal":             "Standard dose.",
        "Mild impairment":    "Dose reduction may be needed; renal clearance reduced.",
        "Moderate impairment":"Reduce insulin dose by 25%. Frequent glucose monitoring essential.",
        "Severe impairment":  "Reduce insulin dose by 50%. Close glucose monitoring. Risk of prolonged hypoglycemia.",
    },
    "Metformin": {
        "Normal":             "Standard dose (up to 2000–2550 mg/day).",
        "Mild impairment":    "Continue with caution. Monitor renal function every 3–6 months.",
        "Moderate impairment":"Reduce dose. CrCl 30–45 mL/min: use with caution, max 1000 mg/day.",
        "Severe impairment":  "CONTRAINDICATED (CrCl <30 mL/min). Risk of lactic acidosis.",
    },
    "Antibiotic": {
        "Normal":             "Standard dose. Follow culture and sensitivity results.",
        "Mild impairment":    "Most antibiotics: standard dose. Check individual agent guidelines.",
        "Moderate impairment":"Many require dose reduction or interval extension. Check specific drug.",
        "Severe impairment":  "Major dose adjustments required for renally cleared antibiotics (aminoglycosides, vancomycin, etc.).",
    },
    "Statin": {
        "Normal":             "Standard dose.",
        "Mild impairment":    "Standard dose.",
        "Moderate impairment":"Most statins: standard dose. Rosuvastatin: limit to 10 mg/day if CrCl <30.",
        "Severe impairment":  "Rosuvastatin: max 10 mg/day. Other statins: standard dose with monitoring.",
    },
    "PPI": {
        "Normal":             "Standard dose.",
        "Mild impairment":    "Standard dose.",
        "Moderate impairment":"Standard dose. No renal adjustment required.",
        "Severe impairment":  "Standard dose. No renal adjustment required.",
    },
}


def get_dose_recommendation(generic_name: str, crcl: float) -> dict:
    """
    Return dose adjustment recommendation for a drug given CrCl.

    Returns dict: {drug, crcl, category, recommendation, notes}
    """
    category = get_renal_category(crcl)
    rules = _load_rules()

    # Try to get specific drug notes from EDA data
    eda_notes = []
    drug_key = None
    for key in rules:
        if key.lower() == generic_name.lower():
            drug_key = key
            eda_notes = rules[key].get("notes", [])
            break

    # Get class-level guidance
    class_rec = None
    for cls, guidance in CLASS_GUIDANCE.items():
        if cls.lower() == generic_name.lower():
            class_rec = guidance.get(category, "No specific guidance available.")
            break

    if class_rec:
        recommendation = class_rec
    elif eda_notes:
        recommendation = f"Renal adjustment required. EDA guidance available — consult dose notes."
    elif category == "Normal":
        recommendation = "No dose adjustment required for normal renal function."
    else:
        recommendation = f"No specific renal dose data available for {generic_name}. Consult pharmacist or drug monograph."

    return {
        "drug": generic_name,
        "crcl": crcl,
        "category": category,
        "recommendation": recommendation,
        "eda_notes": eda_notes[:4] if eda_notes else [],
        "has_eda_data": bool(drug_key),
    }


def get_dose_recommendations_for_list(generics: list, crcl: float) -> list:
    """Get dose recommendations for a list of generic drug names."""
    return [get_dose_recommendation(g, crcl) for g in generics]