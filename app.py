"""Clinical Pharmacist Decision Support System — Flask Application."""
from flask import Flask, jsonify, render_template, request
from core.petient_store import get_all_patients, get_patient, create_patient, update_patient
from core.crcl import calculate_crcl, get_renal_category
from core.mapper import map_medications_list
from core.dose import get_dose_recommendations_for_list
from core.interactions import check_interactions
from core.report import generate_report
from ai.chat_service import chat

app = Flask(__name__)

# ─── Pages ──────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("index.html")


# ─── Patients ────────────────────────────────────────────────────────────────

@app.route("/patients", methods=["GET"])
def patients_list():
    try:
        patients = get_all_patients()
        # Return lightweight list
        summary = [{
            "id": p["id"],
            "name": p["name"],
            "age": p["age"],
            "sex": p["sex"],
            "weight": p["weight"],
            "department": p.get("department", ""),
            "diagnosis": p.get("diagnosis", ""),
        } for p in patients]
        return jsonify({"patients": summary})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/patients/<patient_id>", methods=["GET"])
def patient_detail(patient_id):
    patient = get_patient(patient_id)
    if not patient:
        return jsonify({"error": "Patient not found"}), 404
    return jsonify(patient)


@app.route("/patients/create", methods=["POST"])
def patient_create():
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data provided"}), 400
    try:
        patient = create_patient(data)
        return jsonify({"success": True, "patient": patient}), 201
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/patients/update", methods=["POST"])
def patient_update():
    data = request.get_json()
    if not data or "patient_id" not in data:
        return jsonify({"error": "patient_id is required"}), 400
    try:
        labs = data.get("labs")
        medications = data.get("medications")
        patient = update_patient(data["patient_id"], labs=labs, medications=medications)
        return jsonify({"success": True, "patient": patient})
    except ValueError as e:
        return jsonify({"error": str(e)}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ─── Clinical Analysis ────────────────────────────────────────────────────────

@app.route("/analyze", methods=["POST"])
def analyze():
    data = request.get_json()
    if not data or "patient_id" not in data:
        return jsonify({"error": "patient_id is required"}), 400

    patient = get_patient(data["patient_id"])
    if not patient:
        return jsonify({"error": "Patient not found"}), 404

    labs = patient.get("labs", [])
    if not labs:
        return jsonify({"error": "No lab results for this patient"}), 400

    try:
        latest_lab = sorted(labs, key=lambda x: x.get("date", ""))[-1]
        scr = latest_lab["serum_creatinine"]

        crcl = calculate_crcl(patient["age"], patient["weight"], scr, patient["sex"])
        category = get_renal_category(crcl)
        mapped = map_medications_list(patient.get("medications", []))
        generics = [d["generic"] for d in mapped if d["generic"] != "unknown"]
        dose_recs = get_dose_recommendations_for_list(generics, crcl)
        interactions = check_interactions(patient.get("medications", []) + generics)

        return jsonify({
            "patient": patient,
            "latest_creatinine": scr,
            "latest_lab_date": latest_lab.get("date"),
            "crcl": crcl,
            "renal_category": category,
            "mapped_drugs": mapped,
            "dose_recommendations": dose_recs,
            "interactions": interactions,
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ─── Report ───────────────────────────────────────────────────────────────────

@app.route("/report", methods=["POST"])
def report():
    data = request.get_json()
    if not data or "patient_id" not in data:
        return jsonify({"error": "patient_id is required"}), 400

    patient = get_patient(data["patient_id"])
    if not patient:
        return jsonify({"error": "Patient not found"}), 404

    try:
        rep = generate_report(patient)
        return jsonify(rep)
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ─── Chat ─────────────────────────────────────────────────────────────────────

@app.route("/chat", methods=["POST"])
def chat_endpoint():
    data = request.get_json()
    if not data or "patient_id" not in data or "message" not in data:
        return jsonify({"error": "patient_id and message are required"}), 400

    patient = get_patient(data["patient_id"])
    if not patient:
        return jsonify({"error": "Patient not found"}), 404

    if not patient.get("labs"):
        return jsonify({"error": "Generate report first to enable chat"}), 400

    try:
        report = generate_report(patient)
        reply = chat(report, data["message"])
        return jsonify({"reply": reply})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True, port=6767,host="0.0.0.0")