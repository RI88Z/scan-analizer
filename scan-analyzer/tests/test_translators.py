import unittest
from unittest.mock import Mock, patch, MagicMock
import os
import sys
from io import StringIO

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../src/scan_analyzer/')))

from translators import get_translator, BaseTranslator, GoogleTranslator, DeepLTranslator
from document_classes import Document, Page
from PIL import Image


class TestBaseTranslator(unittest.TestCase):
    """Test the abstract base translator class."""

    def test_abstract_methods(self):
        """Test that BaseTranslator cannot be instantiated directly."""
        with self.assertRaises(TypeError):
            BaseTranslator()

    def test_concrete_class_implements_abstract_methods(self):
        """Test that concrete classes implement all abstract methods."""
        # This should work without errors
        with patch('translators.google_translator.GoogleTrans'):
            google_translator = GoogleTranslator()
            self.assertTrue(hasattr(google_translator, 'translate_text'))
            self.assertTrue(hasattr(google_translator, 'translate_document'))


class TestGoogleTranslator(unittest.TestCase):
    """Test the Google Translator implementation."""

    def setUp(self):
        """Set up test fixtures."""
        self.mock_google_client = Mock()
        self.patcher = patch('translators.google_translator.GoogleTrans', return_value=self.mock_google_client)
        self.patcher.start()
        self.translator = GoogleTranslator()

    def tearDown(self):
        """Clean up after tests."""
        self.patcher.stop()

    def test_initialization(self):
        """Test that GoogleTranslator initializes correctly."""
        self.assertEqual(self.translator.client, self.mock_google_client)

    def test_translate_text_empty(self):
        """Test translating empty text."""
        result = self.translator.translate_text("", "es")
        self.assertEqual(result, "")

        result = self.translator.translate_text("   ", "es")
        self.assertEqual(result, "   ")

    def test_translate_text_with_source_lang(self):
        """Test translation with specified source language."""
        self.mock_google_client.translate.return_value.text = "Hola Mundo"

        result = self.translator.translate_text("Hello World", "es", "en")

        self.mock_google_client.translate.assert_called_once_with(
            "Hello World", src="en", dest="es"
        )
        self.assertEqual(result, "Hola Mundo")

    def test_translate_text_auto_source(self):
        """Test translation with automatic source language detection."""
        self.mock_google_client.translate.return_value.text = "Bonjour le monde"

        result = self.translator.translate_text("Hello World", "fr")

        self.mock_google_client.translate.assert_called_once_with(
            "Hello World", src="auto", dest="fr"
        )
        self.assertEqual(result, "Bonjour le monde")

    def test_translate_document(self):
        """Test document translation."""
        # Create a mock document with pages
        doc = Document("test.pdf")
        page1 = Page(0, Image.new('RGB', (100, 100)), "Hello World")
        page2 = Page(1, Image.new('RGB', (100, 100)), "Good morning")
        doc.add_page(page1)
        doc.add_page(page2)

        # Mock the translate_text method to return different translations
        with patch.object(self.translator, 'translate_text') as mock_translate:
            mock_translate.side_effect = ["Hola Mundo", "Buenos días"]

            result = self.translator.translate_document(doc, "es", "en")

            # Check that translate_text was called for each page
            self.assertEqual(mock_translate.call_count, 2)
            mock_translate.assert_any_call("Hello World", "es", "en")
            mock_translate.assert_any_call("Good morning", "es", "en")

            # Check that document was modified in place
            self.assertEqual(doc.pages[0].text, "Hola Mundo")
            self.assertEqual(doc.pages[1].text, "Buenos días")

            # Check that the same document instance was returned
            self.assertEqual(result, doc)

    def test_translate_document_with_none_text(self):
        """Test document translation with pages having None text."""
        doc = Document("test.pdf")
        page1 = Page(0, Image.new('RGB', (100, 100)), None)
        page2 = Page(1, Image.new('RGB', (100, 100)), "Good morning")
        doc.add_page(page1)
        doc.add_page(page2)

        with patch.object(self.translator, 'translate_text') as mock_translate:
            mock_translate.return_value = "Buenos días"

            result = self.translator.translate_document(doc, "es", "en")

            # Should only call translate_text for non-None text
            mock_translate.assert_called_once_with("Good morning", "es", "en")

            # Page with None text should remain None
            self.assertIsNone(doc.pages[0].text)
            self.assertEqual(doc.pages[1].text, "Buenos días")


class TestDeepLTranslator(unittest.TestCase):
    """Test the DeepL Translator implementation."""

    def setUp(self):
        """Set up test fixtures."""
        self.mock_deepl_client = Mock()
        self.patcher = patch('translators.deepl_translator.deepl.Translator', return_value=self.mock_deepl_client)
        self.patcher.start()

        # Set up environment variable for API key
        self.original_env = os.environ.get('DEEPL_API_KEY')
        os.environ['DEEPL_API_KEY'] = 'test-api-key'

    def tearDown(self):
        """Clean up after tests."""
        self.patcher.stop()
        # Restore original environment
        if self.original_env is not None:
            os.environ['DEEPL_API_KEY'] = self.original_env
        else:
            del os.environ['DEEPL_API_KEY']

    def test_initialization_with_env_var(self):
        """Test that DeepLTranslator initializes with environment variable."""
        translator = DeepLTranslator()
        self.assertEqual(translator.api_key, 'test-api-key')
        self.assertEqual(translator.client, self.mock_deepl_client)

    def test_initialization_with_api_key(self):
        """Test that DeepLTranslator initializes with provided API key."""
        translator = DeepLTranslator(api_key="provided-key")
        self.assertEqual(translator.api_key, "provided-key")

    def test_initialization_no_api_key(self):
        """Test that DeepLTranslator raises error when no API key is available."""
        # Temporarily remove the environment variable
        del os.environ['DEEPL_API_KEY']

        with self.assertRaises(ValueError) as context:
            DeepLTranslator()

        self.assertIn("Brak klucza API dla DeepL", str(context.exception))

    def test_translate_text_empty(self):
        """Test translating empty text."""
        translator = DeepLTranslator()
        result = translator.translate_text("", "es")
        self.assertEqual(result, "")

        result = translator.translate_text("   ", "es")
        self.assertEqual(result, "   ")

    def test_translate_text_with_source_lang(self):
        """Test translation with specified source language."""
        translator = DeepLTranslator()
        self.mock_deepl_client.translate_text.return_value.text = "Hola Mundo"

        result = translator.translate_text("Hello World", "es", "en")

        self.mock_deepl_client.translate_text.assert_called_once_with(
            "Hello World",
            source_lang="EN",
            target_lang="ES"
        )
        self.assertEqual(result, "Hola Mundo")

    def test_translate_text_auto_source(self):
        """Test translation with automatic source language detection."""
        translator = DeepLTranslator()
        self.mock_deepl_client.translate_text.return_value.text = "Bonjour le monde"

        result = translator.translate_text("Hello World", "fr")

        self.mock_deepl_client.translate_text.assert_called_once_with(
            "Hello World",
            source_lang=None,
            target_lang="FR"
        )
        self.assertEqual(result, "Bonjour le monde")

    def test_translate_document(self):
        """Test document translation."""
        translator = DeepLTranslator()

        # Create a mock document with pages
        doc = Document("test.pdf")
        page1 = Page(0, Image.new('RGB', (100, 100)), "Hello World")
        page2 = Page(1, Image.new('RGB', (100, 100)), "Good morning")
        doc.add_page(page1)
        doc.add_page(page2)

        # Mock the translate_text method to return different translations
        with patch.object(translator, 'translate_text') as mock_translate:
            mock_translate.side_effect = ["Hola Mundo", "Buenos días"]

            result = translator.translate_document(doc, "es", "en")

            # Check that translate_text was called for each page
            self.assertEqual(mock_translate.call_count, 2)
            mock_translate.assert_any_call("Hello World", "es", "en")
            mock_translate.assert_any_call("Good morning", "es", "en")

            # Check that document was modified in place
            self.assertEqual(doc.pages[0].text, "Hola Mundo")
            self.assertEqual(doc.pages[1].text, "Buenos días")

            # Check that the same document instance was returned
            self.assertEqual(result, doc)


class TestTranslatorFactory(unittest.TestCase):
    """Test the translator factory function."""

    @patch('translators.translator_factory.GoogleTranslator')
    def test_get_google_translator(self, mock_google):
        """Test getting Google translator from factory."""
        mock_instance = Mock()
        mock_google.return_value = mock_instance

        translator = get_translator("google")

        mock_google.assert_called_once()
        self.assertEqual(translator, mock_instance)

    @patch('translators.translator_factory.DeepLTranslator')
    def test_get_deepl_translator(self, mock_deepl):
        """Test getting DeepL translator from factory."""
        mock_instance = Mock()
        mock_deepl.return_value = mock_instance

        translator = get_translator("deepl", api_key="test-key")

        mock_deepl.assert_called_once_with(api_key="test-key")
        self.assertEqual(translator, mock_instance)

    def test_get_unknown_translator(self):
        """Test getting unknown translator type."""
        with self.assertRaises(ValueError) as context:
            get_translator("unknown")

        self.assertIn("Unknown translator type: unknown", str(context.exception))


class TestIntegration(unittest.TestCase):
    """Integration tests for the complete translator system."""

    @patch('translators.google_translator.GoogleTrans')
    def test_google_translator_integration(self, mock_google_class):
        """Test Google translator integration."""
        mock_client = Mock()
        mock_google_class.return_value = mock_client
        mock_client.translate.return_value.text = "Texto traducido"

        # Get translator through factory
        translator = get_translator("google")
        result = translator.translate_text("Translated text", "es", "en")

        self.assertEqual(result, "Texto traducido")

    @patch('translators.deepl_translator.deepl.Translator')
    def test_deepl_translator_integration(self, mock_deepl_class):
        """Test DeepL translator integration."""
        mock_client = Mock()
        mock_deepl_class.return_value = mock_client
        mock_client.translate_text.return_value.text = "Texto traducido"

        # Get translator through factory
        translator = get_translator("deepl", api_key="test-key")
        result = translator.translate_text("Translated text", "es", "en")

        self.assertEqual(result, "Texto traducido")


if __name__ == '__main__':
    unittest.main()