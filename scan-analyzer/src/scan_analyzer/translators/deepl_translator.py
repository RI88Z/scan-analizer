import os

import deepl

from .base_translator import BaseTranslator


class DeepLTranslator(BaseTranslator):
    """Translator implementation using DeepL API."""

    def __init__(self, api_key: str | None = None):
        self.api_key = api_key or os.getenv("DEEPL_API_KEY")
        if not self.api_key:
            raise ValueError(
                "Brak klucza API dla DeepL. Ustaw zmienną środowiskową DEEPL_API_KEY."
            )
        self.client = deepl.Translator(self.api_key)

    def translate_text(
        self, text: str, target_lang: str, source_lang: str | None = None
    ) -> str:
        if not text.strip():
            return text
        result = self.client.translate_text(
            text,
            source_lang=source_lang.upper() if source_lang else None,
            target_lang=target_lang.upper(),
        )
        return result.text
