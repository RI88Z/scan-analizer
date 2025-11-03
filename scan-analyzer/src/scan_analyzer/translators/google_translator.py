# translator/google_translator.py
from googletrans import Translator as GoogleTrans
from .base_translator import BaseTranslator

class GoogleTranslator(BaseTranslator):
    """Translator implementation using Google Translate API."""

    def __init__(self):
        self.client = GoogleTrans()

    def translate_text(self, text: str, target_lang: str, source_lang: str | None = None) -> str:
        if not text.strip():
            return text
        result = self.client.translate(text, src=source_lang or "auto", dest=target_lang)
        return result.text
