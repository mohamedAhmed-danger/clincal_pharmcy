"""Generate full clinical pharmacist report for a patient."""
from core.crcl import calculate_crcl, get_renal_category
from core.mapper import map_medications_list
from core.dose import get_dose_recommendations_for_list
from core.interactions import check_interactions


def generate_report(patient: dict) -> dict:
    """
    Build a structured clinical report for a patient.

    Returns comprehensive report dict.
    """
    # ── Latest lab value ─────────────────────────────────────────────────────
    labs = patient.get("labs", [])
    if not labs:
        raise ValueError("No lab results available for this patient.")

    latest_lab = sorted(labs, key=lambda x: x.get("date", ""))[-1]
    latest_scr = latest_lab["serum_creatinine"]

    # ── CrCl Calculation ─────────────────────────────────────────────────────
    crcl = calculate_crcl(
        age=patient["age"],
        weight=patient["weight"],
        serum_creatinine=latest_scr,
        sex=patient["sex"],
    )
    renal_category = get_renal_category(crcl)

    # ── Drug Mapping ─────────────────────────────────────────────────────────
    medications = patient.get("medications", [])
    mapped_drugs = map_medications_list(medications)
    generics = [d["generic"] for d in mapped_drugs if d["generic"] != "unknown"]

    # ── Dose Recommendations ──────────────────────────────────────────────────
    dose_recs = get_dose_recommendations_for_list(generics, crcl)

    # ── Interaction Check ─────────────────────────────────────────────────────
    all_names = medications + generics
    interactions = check_interactions(all_names)

    # ── Warnings ─────────────────────────────────────────────────────────────
    warnings = _build_warnings(patient, crcl, renal_category, dose_recs, interactions)

    # ── Assemble Report ───────────────────────────────────────────────────────
    report = {
        "patient": {
            "id": patient["id"],
            "name": patient["name"],
            "age": patient["age"],
            "sex": patient["sex"],
            "weight": patient["weight"],
            "department": patient.get("department", ""),
            "diagnosis": patient.get("diagnosis", ""),
            "comorbidities": patient.get("comorbidities", ""),
        },
        "latest_lab": latest_lab,
        "latest_creatinine": latest_scr,
        "crcl": crcl,
        "renal_category": renal_category,
        "mapped_drugs": mapped_drugs,
        "dose_recommendations": dose_recs,
        "interactions": interactions,
        "warnings": warnings,
        "lab_trend": labs,
    }
    return report


def _build_warnings(patient, crcl, category, dose_recs, interactions) -> list:
    """Build clinical warnings list."""
    warnings = []

    if category == "Severe impairment":
        warnings.append({
            "level": "critical",
            "message": f"⚠️ SEVERE RENAL IMPAIRMENT (CrCl {crcl} mL/min). Immediate dose review required for ALL renally cleared medications."
        })
    elif category == "Moderate impairment":
        warnings.append({
            "level": "warning",
            "message": f"⚠️ Moderate renal impairment detected (CrCl {crcl} mL/min). Review dose adjustments below."
        })

    # Metformin contraindication
    meds_lower = [m.lower() for m in patient.get("medications", [])]
    if any("metformin" in m for m in meds_lower) and crcl < 30:
        warnings.append({
            "level": "critical",
            "message": "🚫 METFORMIN CONTRAINDICATED: CrCl < 30 mL/min. Risk of life-threatening lactic acidosis. Discontinue immediately."
        })
    elif any("metformin" in m for m in meds_lower) and crcl < 45:
        warnings.append({
            "level": "warning",
            "message": "⚠️ METFORMIN CAUTION: CrCl 30–45 mL/min. Use with caution, max 1000 mg/day. Monitor renal function."
        })

    # Dual RAAS blockade
    has_ace = any("ace" in m or "inhibitor" in m for m in meds_lower)
    has_arb = any("arb" in m for m in meds_lower)
    if has_ace and has_arb:
        warnings.append({
            "level": "critical",
            "message": "🚫 DUAL RAAS BLOCKADE: Concurrent ACE inhibitor + ARB. High risk of hypotension, hyperkalemia, and renal failure."
        })

    # Major interactions
    major_ixns = [i for i in interactions if i["severity"] == "major"]
    for ixn in major_ixns:
        warnings.append({
            "level": "critical",
            "message": f"⚠️ MAJOR INTERACTION: {ixn['drug_a']} + {ixn['drug_b']} — {ixn['description']}"
        })

    # Elderly high-risk
    if patient["age"] >= 75 and category != "Normal":
        warnings.append({
            "level": "warning",
            "message": f"⚠️ ELDERLY PATIENT (age {patient['age']}): Increased risk of drug toxicity with renal impairment. Consider nephrology consult."
        })

    return warnings