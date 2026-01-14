from .languages import (
    OCR_LANGUAGE_MAP,
    OCR_LANGUAGES,
    TRANSLATION_LANGUAGE_MAP,
    TRANSLATION_TARGET_LANGUAGES,
    get_all_languages,
    get_available_language_codes,
    get_default_language_code,
    # get_language_by_code,
    get_ocr_code,
    get_translation_languages,
    is_valid_language_code,
    is_valid_target_language,
)

__all__ = [
    "OCR_LANGUAGES",
    "TRANSLATION_TARGET_LANGUAGES",
    "OCR_LANGUAGE_MAP",
    "TRANSLATION_LANGUAGE_MAP",
    # "get_language_by_code",
    "get_all_languages",
    "is_valid_language_code",
    "get_available_language_codes",
    "get_default_language_code",
    "get_ocr_code",
    "get_translation_languages",
    "is_valid_target_language",
]
