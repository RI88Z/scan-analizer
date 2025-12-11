"""
Language configuration for OCR processing.
Contains mapping between language codes and their full names.
"""
from typing import Optional

AVAILABLE_LANGUAGES = [
    {
        "code": "pl",
        "ocr_code": "pol",
        "name": "Polish",
        "native_name": "Polski",
    },
    {
        "code": "en",
        "ocr_code": "eng",
        "name": "English",
        "native_name": "English"
    }
]

# Create a mapping for quick lookup by code
LANGUAGE_MAP = {lang["code"]: lang for lang in AVAILABLE_LANGUAGES}

def get_language_by_code(code: str) -> dict:
    """Get language information by code."""
    return LANGUAGE_MAP.get(code)

def get_all_languages() -> list:
    """Get all available languages."""
    return AVAILABLE_LANGUAGES

def get_available_language_codes() -> list:
    """Get all available language codes"""
    return [lang["code"] for lang in AVAILABLE_LANGUAGES]

def is_valid_language_code(code: str) -> bool:
    """Check if a language code is valid."""
    return code in LANGUAGE_MAP

def get_default_language_code() -> str:
    """Get default language (English)"""
    return "en"

def get_ocr_code(code: str) -> Optional[str]:
    """Get OCR language code version"""
    return next((lang["ocr_code"] for lang in AVAILABLE_LANGUAGES if lang["code"] == code), None)
