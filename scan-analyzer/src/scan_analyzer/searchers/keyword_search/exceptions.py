from .language_config import LANGUAGE_MODELS


class UnsupportedSemanticSearcherLanguage(Exception):
    def __init__(self, lang):
        super().__init__(
            f"{lang} is not supported. Supported languages: {', '.join(LANGUAGE_MODELS.keys())}"
        )
