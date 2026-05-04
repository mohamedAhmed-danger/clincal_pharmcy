import os

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
GEMINI_MODEL = "gemini-2.5-flash"

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
PATIENTS_FILE = os.path.join(DATA_DIR, "patients.json")
DRUGS_FILE    = os.path.join(DATA_DIR, "drugs.json")
DOSE_RULES_FILE = os.path.join(DATA_DIR, "dose_rules.json")
INTERACTIONS_FILE = os.path.join(DATA_DIR, "interactions.json")