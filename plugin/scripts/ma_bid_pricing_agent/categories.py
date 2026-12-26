"""Service categories, mirroring CMS MA BPT Worksheets 1-4 (rows a-r)."""

MA_SERVICE_CATEGORIES: dict[str, str] = {
    "a": "Inpatient Facility",
    "b": "Skilled Nursing Facility",
    "c": "Home Health",
    "d": "Ambulance",
    "e": "DME/Prosthetics/Diabetes",
    "f": "OP Facility - Emergency",
    "g": "OP Facility - Surgery",
    "h": "OP Facility - Other",
    "i": "Professional",
    "j": "Part B Rx",
    "k": "Other Medicare Part B",
    "l": "Transportation (Non-Covered)",
    "m": "Dental (Non-Covered)",
    "n": "Vision (Non-Covered)",
    "o": "Hearing (Non-Covered)",
    "p": "Suppl. Ben. Chpt 4 (Non-Covered)",
    "q": "Other Non-Covered",
}

#: Categories that are Medicare-covered (Part A/B); the rest are supplemental.
MEDICARE_COVERED = set("abcdefghijk")

#: Part D script types, mirroring CMS PD BPT Worksheet 2 (rows 1-8).
PD_SCRIPT_TYPES: list[str] = [
    "retail_generic",
    "retail_preferred_brand",
    "retail_non_preferred_brand",
    "retail_specialty",
    "mail_generic",
    "mail_preferred_brand",
    "mail_non_preferred_brand",
    "mail_specialty",
]
