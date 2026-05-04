"""Brand name → Generic name mapping using EDA drugs database."""
import json
from config import DRUGS_FILE


def _load_drugs():
    try:
        with open(DRUGS_FILE, "r") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def map_brand_to_generic(brand_name: str) -> str:
    """
    Map a brand/trade name to its generic drug name.
    Also accepts drug classes (e.g. 'Diuretic', 'ACE inhibitor') — returns as-is.
    Returns 'unknown' if not found.
    """
    drugs = _load_drugs()
    brand_lower = brand_name.strip().lower()

    # Check known drug classes FIRST — these should not fuzzy-match to generics
    known_classes = [
        "ACE inhibitor", "ARB", "Beta-blocker", "Calcium channel blocker",
        "Diuretic", "Insulin", "Metformin", "Antibiotic", "Statin", "PPI",
    ]
    for cls in known_classes:
        if brand_lower == cls.lower():
            return cls  # Return class name unchanged

    # Direct generic match
    for generic in drugs:
        if generic.lower() == brand_lower:
            return generic

    # Exact brand/trade name match
    for generic, brands in drugs.items():
        for brand in brands:
            if brand.lower() == brand_lower:
                return generic

    # Partial brand match (brand input is contained within trade name)
    for generic, brands in drugs.items():
        for brand in brands:
            b_lower = brand.lower()
            if brand_lower in b_lower and len(brand_lower) > 4:
                return generic

    return "unknown"


def map_medications_list(medications: list) -> list:
    """
    Map a list of brand names / drug classes to generics.
    Returns list of dicts: [{brand, generic}]
    """
    result = []
    for med in medications:
        generic = map_brand_to_generic(med)
        result.append({"brand": med, "generic": generic})
    return result


def get_all_brands() -> list:
    """Return a flat list of all known brand names for autocomplete."""
    drugs = _load_drugs()
    brands = []
    for brand_list in drugs.values():
        brands.extend(brand_list)
    return sorted(brands)