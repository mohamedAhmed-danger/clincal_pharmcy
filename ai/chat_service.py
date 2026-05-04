"""Chat service — builds Gemini prompt from patient report context."""
import json
from ai.gemini_clinet import generate_response


def build_system_context(report: dict) -> str:
    """Convert patient report into a structured context string for Gemini."""
    p = report["patient"]
    interactions_text = ""
    if report["interactions"]:
        lines = [f"  - {i['drug_a']} + {i['drug_b']} [{i['severity'].upper()}]: {i['description']}"
                 for i in report["interactions"]]
        interactions_text = "\n".join(lines)
    else:
        interactions_text = "  No significant interactions detected."

    warnings_text = "\n".join(
        [f"  [{w['level'].upper()}] {w['message']}" for w in report.get("warnings", [])]
    ) or "  No critical warnings."

    dose_text = "\n".join([
        f"  - {r['drug']}: {r['recommendation']}"
        for r in report.get("dose_recommendations", [])
    ]) or "  No dose recommendations generated."

    mapped_text = ", ".join([
        f"{d['brand']} → {d['generic']}" for d in report.get("mapped_drugs", [])
    ]) or "None"

    context = f"""
=== PATIENT CLINICAL REPORT ===
Patient: {p['name']} | ID: {p['id']}
Age: {p['age']} years | Sex: {p['sex'].capitalize()} | Weight: {p['weight']} kg
Department: {p.get('department', 'N/A')} | Diagnosis: {p.get('diagnosis', 'N/A')}
Comorbidities: {p.get('comorbidities', 'None')}

RENAL FUNCTION:
  Latest Serum Creatinine: {report['latest_creatinine']} mg/dL (Date: {report['latest_lab'].get('date', 'N/A')})
  Creatinine Clearance (CrCl): {report['crcl']} mL/min
  Renal Category: {report['renal_category']}

MEDICATIONS (Brand → Generic):
  {mapped_text}

DOSE ADJUSTMENT RECOMMENDATIONS:
{dose_text}

DRUG-DRUG INTERACTIONS:
{interactions_text}

CLINICAL WARNINGS:
{warnings_text}
=== END OF REPORT ===
"""
    return context.strip()


def chat(report: dict, user_message: str) -> str:
    """
    Send a clinical question to Gemini with patient context.
    The AI is instructed to only answer based on the provided report.
    """
    context = build_system_context(report)

    prompt = f"""You are a Clinical Pharmacist AI Assistant in a hospital setting.
You have access ONLY to the following patient report. Answer questions based solely on this data.
If the question cannot be answered from the report, respond: "Not enough data available in the patient record."

{context}

Respond as a professional clinical pharmacist: be concise, evidence-based, and clinically precise.
When relevant, mention the CrCl value ({report['crcl']} mL/min), the renal category ({report['renal_category']}),
and interaction severity. Do not speculate beyond the provided data.

Pharmacist question: {user_message}

Clinical response:"""

    try:
        return generate_response(prompt)
    except Exception as e:
        return f"AI service error: {str(e)}"