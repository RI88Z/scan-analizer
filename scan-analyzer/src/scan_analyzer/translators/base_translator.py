# translator/base_translator.py
from abc import ABC, abstractmethod

class BaseTranslator(ABC):
    """Abstract base class for translators."""

    @abstractmethod
    def translate_text(self, text: str, target_lang: str, source_lang: str | None = None) -> str:
        """Translates the given text from source_lang to target_lang."""
        pass

    def translate_document(self, document, target_lang: str, source_lang: str | None = None):
        """Translates the entire document."""
        for page in document.pages:
            translated_text = self.translate_text(page.text, target_lang, source_lang)
            page.text = translated_text
        return document
