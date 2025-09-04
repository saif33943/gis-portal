from typing import Dict, Optional
import re

try:
    import spacy
    _NLP = spacy.blank("en")
    # Add simple matcher-like rules using regex for MVP; can be replaced with spaCy Matcher
except Exception:  # Fallback if spaCy load fails in container build
    _NLP = None


CATEGORY_SYNONYMS = {

    # Dutch spatial data categories
    "pand_gebied": ["pand gebied", "flood area", "flood zone", "water management area", "pandgebied", "pand"],
    "postal_code": ["postal code", "zip code", "postcode", "address"],
    # Additional Dutch terms
    "gebouw": ["gebouw", "building", "house", "apartment", "residential"],
    "buitenruimte": ["buitenruimte", "outdoor space", "garden", "terrace", "balcony"],
    "complex": ["complex", "residential complex", "building complex"],
    "bouwblok": ["bouwblok", "building block", "block"],
    # Street name categories
    "street": ["street", "straat", "road", "weg", "laan", "meent", "rietmeent", "schapenmeent", "jaagmeent"]
}


LOCATION_HINT_WORDS = {
    "proximity": ["near", "around", "within", "radius", "close to"],
    "region": ["in", "inside", "within region"],
}


def parse_query_spacy(query: str) -> Dict[str, Optional[str]]:
    q = query.strip()
    q_lower = q.lower()
    parsed: Dict[str, Optional[str]] = {"category": None, "location": None, "spatial_filter": None}

    # Category via synonyms
    for key, terms in CATEGORY_SYNONYMS.items():
        for t in terms:
            if t in q_lower:
                parsed["category"] = key
                break
        if parsed["category"]:
            break

    # Spatial filter by cue words
    for filt, words in LOCATION_HINT_WORDS.items():
        if any(w in q_lower for w in words):
            parsed["spatial_filter"] = "proximity" if filt == "proximity" else "region"
            break

    # Street name detection
    street_patterns = [
        r"(\w+meent)",  # Matches rietmeent, schapenmeent, jaagmeent
        r"(\w+straat)",  # Matches Dutch street names ending with 'straat'
        r"(\w+weg)",     # Matches Dutch street names ending with 'weg'
        r"(\w+laan)",    # Matches Dutch street names ending with 'laan'
    ]
    
    for pattern in street_patterns:
        m = re.search(pattern, q_lower)
        if m:
            parsed["location"] = m.group(1)
            parsed["category"] = "street"
            break
    
    # Location: heuristics - take last capitalized token sequence (if no street found)
    # Examples: "near Almere", "in Flevoland", "around Lelystad"
    if not parsed["location"]:
        m = re.search(r"(?:near|around|in|inside|within)\s+([A-Z][\w\-]*(?:\s+[A-Z][\w\-]*)*)", q)
        if m:
            parsed["location"] = m.group(1)
        else:
            # Fallback: first Titlecased token
            tokens = [t.strip(",. ") for t in q.split()]
            candidate = next((t for t in tokens if t.istitle()), None)
            parsed["location"] = candidate

    return parsed


def parse_dutch_spatial_query(query: str) -> Dict[str, Optional[str]]:
    """Enhanced parser for Dutch spatial data queries"""
    q = query.strip()
    q_lower = q.lower()
    parsed: Dict[str, Optional[str]] = {"category": None, "location": None, "spatial_filter": None, "filter_type": None}

    # Dutch-specific categories
    dutch_categories = {
        "pand_gebied": ["pand gebied", "flood area", "flood zone", "water management", "pandgebied"],
        "postal_code": ["postal code", "zip code", "postcode", "address"]
    }

    # Check for Dutch categories
    for key, terms in dutch_categories.items():
        for t in terms:
            if t in q_lower:
                parsed["category"] = key
                break
        if parsed["category"]:
            break

    # Check for specific filter types
    if "high risk" in q_lower or "flood risk high" in q_lower:
        parsed["filter_type"] = "high_risk"
    elif "energy label" in q_lower or "energy efficient" in q_lower:
        parsed["filter_type"] = "energy_label"
    elif "postal code" in q_lower or "postcode" in q_lower:
        parsed["filter_type"] = "postal_code"
    elif "evacuation" in q_lower:
        parsed["filter_type"] = "evacuation_zone"

    # Location detection (same as before)
    m = re.search(r"(?:near|around|in|inside|within)\s+([A-Z][\w\-]*(?:\s+[A-Z][\w\-]*)*)", q)
    if m:
        parsed["location"] = m.group(1)
    else:
        tokens = [t.strip(",. ") for t in q.split()]
        candidate = next((t for t in tokens if t.istitle()), None)
        parsed["location"] = candidate

    # Spatial filter
    for filt, words in LOCATION_HINT_WORDS.items():
        if any(w in q_lower for w in words):
            parsed["spatial_filter"] = "proximity" if filt == "proximity" else "region"
            break

    return parsed


