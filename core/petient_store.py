"""Patient CRUD operations using patients.json as storage."""
import json
import uuid
from config import PATIENTS_FILE


def _load():
    try:
        with open(PATIENTS_FILE, "r") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def _save(patients):
    with open(PATIENTS_FILE, "w") as f:
        json.dump(patients, f, indent=2)


def get_all_patients():
    return _load()


def get_patient(patient_id):
    for p in _load():
        if p["id"] == patient_id:
            return p
    return None


def create_patient(data):
    """Create a new patient record. Returns the created patient."""
    required = ["name", "age", "sex", "weight"]
    for field in required:
        if field not in data or data[field] == "":
            raise ValueError(f"Missing required field: {field}")

    patients = _load()
    patient = {
        "id": data.get("id") or f"P{str(uuid.uuid4())[:6].upper()}",
        "name": str(data["name"]).strip(),
        "age": int(data["age"]),
        "sex": str(data["sex"]).lower(),
        "weight": float(data["weight"]),
        "department": data.get("department", ""),
        "diagnosis": data.get("diagnosis", ""),
        "comorbidities": data.get("comorbidities", ""),
        "admission_date": data.get("admission_date", ""),
        "discharge_date": data.get("discharge_date", ""),
        "labs": data.get("labs", []),
        "medications": data.get("medications", []),
    }

    # Prevent duplicate IDs
    ids = {p["id"] for p in patients}
    if patient["id"] in ids:
        patient["id"] = f"P{str(uuid.uuid4())[:6].upper()}"

    patients.append(patient)
    _save(patients)
    return patient


def update_patient(patient_id, labs=None, medications=None, extra=None):
    """Add labs/medications to existing patient. Returns updated patient."""
    patients = _load()
    for p in patients:
        if p["id"] == patient_id:
            if labs:
                p.setdefault("labs", []).extend(labs)
                # Keep sorted by date
                p["labs"].sort(key=lambda x: x.get("date", ""))
            if medications is not None:
                p["medications"] = medications
            if extra:
                p.update(extra)
            _save(patients)
            return p
    raise ValueError(f"Patient {patient_id} not found")