from deep_translator import GoogleTranslator as DeepGoogleTranslator

from .base_translator import BaseTranslator


class GoogleTranslator(BaseTranslator):
    """Translator implementation using deep-translator (Google provider)."""

    def __init__(self):
        pass

    def translate_text(
        self, text: str, target_lang: str, source_lang: str | None = None
    ) -> str:
        if not text or not text.strip():
            return ""

        try:
            source = source_lang if source_lang else "auto"

            translator = DeepGoogleTranslator(source=source, target=target_lang)
            return translator.translate(text)
        except Exception as e:
            raise e
