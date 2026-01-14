"""
Language configuration for OCR processing.
Contains mapping between language codes and their full names.
"""

from typing import Optional

OCR_LANGUAGES = [
    {
        "code": "pl",
        "ocr_code": "pol",
        "name": "Polish",
        "native_name": "Polski",
    },
    {"code": "en", "ocr_code": "eng", "name": "English", "native_name": "English"},
]

TRANSLATION_TARGET_LANGUAGES = [
    {"code": "pl", "name": "Polish"},
    {"code": "en", "name": "English"},
    {"code": "de", "name": "German"},
    {"code": "es", "name": "Spanish"},
    {"code": "fr", "name": "French"},
]

# Create a mapping for quick lookup by code
OCR_LANGUAGE_MAP = {lang["code"]: lang for lang in OCR_LANGUAGES}
TRANSLATION_LANGUAGE_MAP = {lang["code"]: lang for lang in TRANSLATION_TARGET_LANGUAGES}


def get_all_languages() -> list:
    """Get all available OCR languages."""
    return OCR_LANGUAGES


def get_available_language_codes() -> list:
    """Get all available OCR language codes"""
    return [lang["code"] for lang in OCR_LANGUAGES]


def is_valid_language_code(code: str) -> bool:
    """Check if a language code is valid for OCR."""
    return code in OCR_LANGUAGE_MAP


def get_ocr_code(code: str) -> Optional[str]:
    """Get OCR language code version"""
    return next(
        (lang["ocr_code"] for lang in OCR_LANGUAGES if lang["code"] == code), None
    )


def get_default_language_code() -> str:
    return "en"


def get_translation_languages() -> list:
    """Get available target languages for translation."""
    return TRANSLATION_TARGET_LANGUAGES


def is_valid_target_language(code: str) -> bool:
    """Check if language code is a valid translation target."""
    return code in TRANSLATION_LANGUAGE_MAP
