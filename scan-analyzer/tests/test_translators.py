import os
import sys
import unittest
from unittest.mock import Mock, patch

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../src")))

try:
    from scan_analyzer.translators.base_translator import BaseTranslator
    from scan_analyzer.translators.deepl_translator import DeepLTranslator
    from scan_analyzer.translators.google_translator import GoogleTranslator
    from scan_analyzer.translators.translator_factory import get_translator
except ImportError:
    from translators.base_translator import BaseTranslator
    from translators.deepl_translator import DeepLTranslator
    from translators.google_translator import GoogleTranslator
    from translators.translator_factory import get_translator


# ---------------------------------------------------------------------------


class MockPage:
    def __init__(self, text):
        self.text = text
        self.img = None
        self.page_idx = 0


class MockDocument:
    def __init__(self):
        self.pages = []
        self.language = "en"


# ---------------------------------------------------------------------------


class TestBaseTranslator(unittest.TestCase):
    """Testy dla klasy abstrakcyjnej BaseTranslator."""

    def test_cannot_instantiate_abstract_class(self):
        """Sprawdza, czy nie da się utworzyć instancji klasy abstrakcyjnej."""
        with self.assertRaises(TypeError):
            BaseTranslator()

    def test_translate_document_loop(self):
        """Sprawdza, czy metoda translate_document poprawnie iteruje po stronach."""

        class ConcreteTranslator(BaseTranslator):
            def translate_text(self, text, target_lang, source_lang=None):
                return f"Translated: {text}"

        translator = ConcreteTranslator()

        doc = MockDocument()
        doc.pages = [MockPage("Page 1"), MockPage("Page 2")]

        translator.translate_document(doc, "pl")

        self.assertEqual(doc.pages[0].text, "Translated: Page 1")
        self.assertEqual(doc.pages[1].text, "Translated: Page 2")


class TestGoogleTranslator(unittest.TestCase):
    """Testy dla implementacji Google (deep-translator)."""

    @patch("scan_analyzer.translators.google_translator.DeepGoogleTranslator")
    def test_translate_text_basic(self, mock_deep_google):
        """Test podstawowego tłumaczenia."""
        mock_instance = mock_deep_google.return_value
        mock_instance.translate.return_value = "Witaj świecie"

        translator = GoogleTranslator()
        result = translator.translate_text("Hello World", "pl", "en")

        mock_deep_google.assert_called_with(source="en", target="pl")

        mock_instance.translate.assert_called_with("Hello World")
        self.assertEqual(result, "Witaj świecie")

    @patch("scan_analyzer.translators.google_translator.DeepGoogleTranslator")
    def test_translate_text_auto_source(self, mock_deep_google):
        """Test tłumaczenia z automatycznym wykrywaniem języka."""
        mock_instance = mock_deep_google.return_value
        mock_instance.translate.return_value = "Witaj"

        translator = GoogleTranslator()
        translator.translate_text("Hello", "pl")

        mock_deep_google.assert_called_with(source="auto", target="pl")

    def test_translate_empty_string(self):
        """Test obsługi pustego ciągu znaków."""
        translator = GoogleTranslator()
        result = translator.translate_text("", "pl")
        self.assertEqual(result, "")

        result_spaces = translator.translate_text("   ", "pl")
        self.assertEqual(result_spaces, "")


class TestDeepLTranslator(unittest.TestCase):
    """Testy dla implementacji DeepL."""

    def setUp(self):
        self.api_key = "test-api-key"

    @patch("scan_analyzer.translators.deepl_translator.deepl.Translator")
    def test_initialization(self, mock_deepl_lib):
        """Test inicjalizacji z kluczem API."""
        translator = DeepLTranslator(api_key=self.api_key)

        mock_deepl_lib.assert_called_once_with(self.api_key)
        self.assertEqual(translator.api_key, self.api_key)

    def test_initialization_missing_key(self):
        """Test błędu przy braku klucza API (z argumentu i zmiennych środowiskowych)."""
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(ValueError):
                DeepLTranslator(api_key=None)

    @patch("scan_analyzer.translators.deepl_translator.deepl.Translator")
    def test_translate_text(self, mock_deepl_lib):
        """Test tłumaczenia tekstu."""
        mock_client = mock_deepl_lib.return_value
        mock_response = Mock()
        mock_response.text = "Witaj świecie"
        mock_client.translate_text.return_value = mock_response

        translator = DeepLTranslator(api_key=self.api_key)
        result = translator.translate_text("Hello World", "pl", "en")

        mock_client.translate_text.assert_called_once_with(
            "Hello World", source_lang="EN", target_lang="PL"
        )
        self.assertEqual(result, "Witaj świecie")

    @patch("scan_analyzer.translators.deepl_translator.deepl.Translator")
    def test_translate_text_auto_source(self, mock_deepl_lib):
        """Test tłumaczenia DeepL bez podania języka źródłowego."""
        mock_client = mock_deepl_lib.return_value
        mock_response = Mock()
        mock_response.text = "Witaj"
        mock_client.translate_text.return_value = mock_response

        translator = DeepLTranslator(api_key=self.api_key)
        translator.translate_text("Hello", "pl")

        mock_client.translate_text.assert_called_once_with(
            "Hello", source_lang=None, target_lang="PL"
        )


class TestTranslatorFactory(unittest.TestCase):
    """Testy dla fabryki translatorów."""

    @patch("scan_analyzer.translators.translator_factory.GoogleTranslator")
    def test_get_google(self, mock_google_cls):
        """Sprawdza czy fabryka zwraca GoogleTranslator."""
        mock_google_cls.return_value = "GoogleInstance"

        result = get_translator("google")

        self.assertEqual(result, "GoogleInstance")
        mock_google_cls.assert_called_once()

    @patch("scan_analyzer.translators.translator_factory.DeepLTranslator")
    def test_get_deepl(self, mock_deepl_cls):
        """Sprawdza czy fabryka zwraca DeepLTranslator."""
        mock_deepl_cls.return_value = "DeepLInstance"

        result = get_translator("deepl")

        self.assertEqual(result, "DeepLInstance")
        mock_deepl_cls.assert_called_once()

    def test_case_insensitive(self):
        """Sprawdza czy fabryka jest niewrażliwa na wielkość liter."""
        with patch(
            "scan_analyzer.translators.translator_factory.GoogleTranslator"
        ) as mock_google:
            get_translator("GOOGLE")
            mock_google.assert_called()

    def test_unknown_provider(self):
        """Sprawdza czy fabryka rzuca błąd dla nieznanego dostawcy."""
        with self.assertRaises(ValueError):
            get_translator("bing")


if __name__ == "__main__":
    unittest.main()
