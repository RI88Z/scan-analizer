# translator/translator_factory.py
from .google_translator import GoogleTranslator
from .deepl_translator import DeepLTranslator

def get_translator(provider: str = "google"):
    """Returns an instance of the specified translator provider."""
    provider = provider.lower()
    if provider == "deepl":
        return DeepLTranslator()
    elif provider == "google":
        return GoogleTranslator()
    else:
        raise ValueError(f"Unknown translator provider: {provider}")
