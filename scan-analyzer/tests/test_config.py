import unittest
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../src/scan_analyzer/')))

from config import (
    AVAILABLE_LANGUAGES,
    LANGUAGE_MAP,
    get_language_by_code,
    get_all_languages,
    is_valid_language_code,
    get_available_language_codes,
    get_default_language_code
)


class TestLanguageConfig(unittest.TestCase):
    def test_available_languages_structure(self):
        """Test that AVAILABLE_LANGUAGES has correct structure"""
        self.assertIsInstance(AVAILABLE_LANGUAGES, list)
        self.assertGreater(len(AVAILABLE_LANGUAGES), 0)

        for lang in AVAILABLE_LANGUAGES:
            self.assertIn("code", lang)
            self.assertIn("name", lang)
            self.assertIn("native_name", lang)
            self.assertIsInstance(lang["code"], str)
            self.assertIsInstance(lang["name"], str)
            self.assertIsInstance(lang["native_name"], str)

    def test_language_map_structure(self):
        """Test that LANGUAGE_MAP is properly constructed"""
        self.assertIsInstance(LANGUAGE_MAP, dict)
        self.assertEqual(len(LANGUAGE_MAP), len(AVAILABLE_LANGUAGES))

        for lang in AVAILABLE_LANGUAGES:
            self.assertIn(lang["code"], LANGUAGE_MAP)
            self.assertEqual(LANGUAGE_MAP[lang["code"]], lang)

    def test_get_language_by_code_valid(self):
        """Test getting language by valid code"""
        for lang in AVAILABLE_LANGUAGES:
            result = get_language_by_code(lang["code"])
            self.assertIsNotNone(result)
            self.assertEqual(result["code"], lang["code"])
            self.assertEqual(result["name"], lang["name"])

    def test_get_language_by_code_invalid(self):
        """Test getting language by invalid code returns None"""
        result = get_language_by_code("invalid_code")
        self.assertIsNone(result)

        result = get_language_by_code("xx")
        self.assertIsNone(result)

    def test_get_all_languages(self):
        """Test getting all languages"""
        all_langs = get_all_languages()
        self.assertIsInstance(all_langs, list)
        self.assertEqual(all_langs, AVAILABLE_LANGUAGES)
        self.assertEqual(len(all_langs), len(AVAILABLE_LANGUAGES))

    def test_get_available_language_codes(self):
        """Test getting all available language codes"""
        codes = get_available_language_codes()
        self.assertIsInstance(codes, list)

        expected_codes = [lang["code"] for lang in AVAILABLE_LANGUAGES]
        self.assertEqual(codes, expected_codes)

        # Check specific languages exist
        self.assertIn("en", codes)
        self.assertIn("pl", codes)

    def test_is_valid_language_code_valid(self):
        """Test validation of valid language codes"""
        for lang in AVAILABLE_LANGUAGES:
            self.assertTrue(is_valid_language_code(lang["code"]))

        self.assertTrue(is_valid_language_code("en"))
        self.assertTrue(is_valid_language_code("pl"))

    def test_is_valid_language_code_invalid(self):
        """Test validation of invalid language codes"""
        self.assertFalse(is_valid_language_code("invalid"))
        self.assertFalse(is_valid_language_code("xx"))
        self.assertFalse(is_valid_language_code(""))
        self.assertFalse(is_valid_language_code("eng"))  # OCR code, not UI code
        self.assertFalse(is_valid_language_code("pol"))  # OCR code, not UI code

    def test_get_default_language_code(self):
        """Test getting default language code"""
        default = get_default_language_code()
        self.assertIsInstance(default, str)
        self.assertEqual(default, "en")
        # Verify default is a valid language
        self.assertTrue(is_valid_language_code(default))

    def test_english_language_exists(self):
        """Test that English language is available"""
        en_lang = get_language_by_code("en")
        self.assertIsNotNone(en_lang)
        self.assertEqual(en_lang["name"], "English")
        self.assertEqual(en_lang["native_name"], "English")

    def test_polish_language_exists(self):
        """Test that Polish language is available"""
        pl_lang = get_language_by_code("pl")
        self.assertIsNotNone(pl_lang)
        self.assertEqual(pl_lang["name"], "Polish")
        self.assertEqual(pl_lang["native_name"], "Polski")

    def test_language_codes_are_lowercase(self):
        """Test that all language codes are lowercase"""
        for lang in AVAILABLE_LANGUAGES:
            self.assertEqual(lang["code"], lang["code"].lower())

    def test_language_codes_are_unique(self):
        """Test that all language codes are unique"""
        codes = [lang["code"] for lang in AVAILABLE_LANGUAGES]
        self.assertEqual(len(codes), len(set(codes)))


if __name__ == '__main__':
    unittest.main()
