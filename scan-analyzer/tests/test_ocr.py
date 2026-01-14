import unittest
from unittest.mock import patch, MagicMock
import tempfile
import os
from PIL import Image, ImageDraw
import sys

# Add the project root to Python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../src/scan_analyzer/')))

from ocr_utils import extract_text_from_image, preprocess_image
from ocr_processor import run_ocr
from exceptions import (
    OCRBaseError,
    OCRImageNotFoundError,
    OCRProcessingError,
    OCRLanguageNotSupportedError
)
from file_loaders.models import Document, Page


class TestOCRUtils(unittest.TestCase):
    def setUp(self):
        # Create a test image with text
        self.temp_img = tempfile.NamedTemporaryFile(suffix='.png', delete=False)
        img = Image.new('RGB', (300, 100), color='white')
        draw = ImageDraw.Draw(img)
        draw.text((10, 40), "TEST OCR", fill='black')
        img.save(self.temp_img.name)
        img.close()
        self.img_path = self.temp_img.name

    def tearDown(self):
        try:
            os.unlink(self.img_path)
        except Exception:
            pass

    def test_preprocess_image_returns_image(self):
        """Test that preprocess_image returns a PIL Image in grayscale mode"""
        img = Image.open(self.img_path)
        processed = preprocess_image(img)
        self.assertIsInstance(processed, Image.Image)
        self.assertEqual(processed.mode, 'L')

    def test_preprocess_image_invalid_input(self):
        """Test that preprocess_image raises OCRImageNotFoundError for invalid input"""
        with self.assertRaises(OCRImageNotFoundError):
            preprocess_image("not_an_image")

    def test_preprocess_image_quality_improvement(self):
        """Test that preprocessed image has different data than original"""
        img = Image.new('RGB', (100, 100), color='white')
        draw = ImageDraw.Draw(img)
        draw.text((10, 10), "Test", fill='black')

        original_data = list(img.convert("L").getdata())
        processed = preprocess_image(img)
        processed_data = list(processed.getdata())

        # Processed image should be different due to inversion and sharpening
        self.assertNotEqual(processed_data, original_data)

    def test_extract_text_from_image_returns_string(self):
        """Test that extract_text_from_image returns a string"""
        img = Image.open(self.img_path)
        text = extract_text_from_image(img, lang='eng')
        self.assertIsInstance(text, str)

    def test_extract_text_from_blank_image_returns_empty_string(self):
        """Test that extract_text_from_image returns empty string for blank image"""
        blank_img = Image.new('RGB', (200, 100), color='white')
        text = extract_text_from_image(blank_img, lang='eng')
        self.assertEqual(text.strip(), '')

    def test_extract_text_from_image_invalid_input(self):
        """Test that extract_text_from_image raises OCRImageNotFoundError for invalid input"""
        with self.assertRaises(OCRImageNotFoundError):
            extract_text_from_image("not_an_image", lang='eng')

    @patch('ocr_utils.pytesseract.get_languages')
    def test_extract_text_from_image_unsupported_language(self, mock_get_langs):
        """Test that extract_text_from_image raises OCRLanguageNotSupportedError for unsupported language"""
        mock_get_langs.return_value = ['eng', 'spa']
        img = Image.open(self.img_path)

        with self.assertRaises(OCRLanguageNotSupportedError) as context:
            extract_text_from_image(img, lang='invalid_lang')

        self.assertEqual(context.exception.lang, 'invalid_lang')

    @patch('ocr_utils.pytesseract.image_to_string')
    @patch('ocr_utils.pytesseract.get_languages')
    def test_extract_text_from_image_tesseract_error(self, mock_get_langs, mock_image_to_string):
        """Test that extract_text_from_image raises OCRProcessingError on TesseractError"""
        mock_get_langs.return_value = ['eng']
        mock_image_to_string.side_effect = Exception("Tesseract error")

        img = Image.open(self.img_path)

        with self.assertRaises(OCRProcessingError) as context:
            extract_text_from_image(img, lang='eng')

        self.assertIn("Tesseract OCR error", str(context.exception))

    @patch('ocr_utils.pytesseract.get_languages')
    def test_extract_text_from_image_unidentified_image_error(self, mock_get_langs):
        """Test that extract_text_from_image handles UnidentifiedImageError"""
        mock_get_langs.return_value = ['eng']

        # Create a fake image file that will cause UnidentifiedImageError
        with tempfile.NamedTemporaryFile(suffix='.txt', delete=False) as temp_file:
            temp_file.write(b"Not an image file")
            temp_file_path = temp_file.name

        try:
            img = Image.open(temp_file_path)
            with self.assertRaises(OCRImageNotFoundError):
                extract_text_from_image(img, lang='eng')
        finally:
            os.unlink(temp_file_path)

    @patch('ocr_utils.pytesseract.get_languages')
    def test_extract_text_from_image_unexpected_error(self, mock_get_langs):
        """Test that extract_text_from_image wraps unexpected errors in OCRProcessingError"""
        mock_get_langs.return_value = ['eng']

        # Mock an image that will cause an unexpected error
        mock_img = MagicMock()
        mock_img.convert.side_effect = Exception("Unexpected error")

        with self.assertRaises(OCRProcessingError) as context:
            extract_text_from_image(mock_img, lang='eng')

        self.assertIn("Unexpected OCR error", str(context.exception))


class TestOCRProcessor(unittest.TestCase):
    def setUp(self):
        """Set up test documents with pages"""
        self.doc = Document(file_path='dummy.pdf', page_num=2)

        # Create first page with text
        img1 = Image.new('RGB', (200, 100), color='white')
        draw = ImageDraw.Draw(img1)
        draw.text((10, 40), "Hello OCR", fill='black')

        # Create second blank page
        img2 = Image.new('RGB', (200, 100), color='white')

        self.doc.add_page(Page(page_idx=0, img=img1))
        self.doc.add_page(Page(page_idx=1, img=img2))

    def test_run_ocr_updates_page_text(self):
        """Test that run_OCR updates text for pages with None text"""
        result_doc = run_ocr(self.doc, lang='eng')
        self.assertEqual(len(result_doc.pages), 2)
        for page in result_doc.pages:
            self.assertIsInstance(page.text, str)

    def test_run_ocr_does_not_overwrite_existing_text(self):
        """Test that run_ocr doesn't overwrite existing text in pages"""
        self.doc.pages[0].text = "ALREADY SET"
        result_doc = run_ocr(self.doc, lang='eng')
        self.assertEqual(result_doc.pages[0].text, "ALREADY SET")
        # Second page should still be processed
        self.assertIsInstance(result_doc.pages[1].text, str)

    def test_run_ocr_handles_empty_document(self):
        """Test that run_ocr handles empty documents gracefully"""
        empty_doc = Document(file_path='empty.pdf', page_num=0)
        result_doc = run_ocr(empty_doc, lang='eng')
        self.assertEqual(result_doc.page_num, 0)
        self.assertEqual(len(result_doc.pages), 0)

    def test_run_ocr_invalid_input(self):
        """Test that run_ocr raises OCRProcessingError for invalid input"""
        with self.assertRaises(OCRProcessingError):
            run_ocr("not_a_document", lang='eng')

    def test_run_ocr_returns_same_document_instance(self):
        """Test that run_ocr returns the same document instance"""
        doc = Document(file_path='test.pdf', page_num=1)
        img = Image.new('RGB', (100, 100), color='white')
        doc.add_page(Page(page_idx=0, img=img))

        result = run_ocr(doc)
        self.assertIs(result, doc)  # Should be the same instance

    @patch('ocr_processor.extract_text_from_image')
    def test_run_ocr_propagates_ocr_errors(self, mock_extract_text):
        """Test that run_ocr propagates OCR errors properly"""
        mock_extract_text.side_effect = OCRProcessingError("OCR failed")

        with self.assertRaises(OCRProcessingError) as context:
            run_ocr(self.doc, lang='eng')

        self.assertIn("OCR error for page 0", str(context.exception))

    @patch('ocr_processor.extract_text_from_image')
    def test_run_ocr_stops_on_first_error(self, mock_extract_text):
        """Test that run_ocr stops processing when a page fails"""
        # Make first call fail
        mock_extract_text.side_effect = OCRProcessingError("OCR failed")

        with self.assertRaises(OCRProcessingError):
            run_ocr(self.doc, lang='eng')

        # Verify no pages were processed due to the error
        self.assertIsNone(self.doc.pages[0].text)
        self.assertIsNone(self.doc.pages[1].text)

    @patch('ocr_processor.extract_text_from_image')
    def test_run_ocr_partial_processing_before_error(self, mock_extract_text):
        """Test that run_ocr handles partial processing before error"""
        # Make first call succeed, second call fail
        mock_extract_text.side_effect = [
            "Success text",
            OCRProcessingError("OCR failed on second page")
        ]

        with self.assertRaises(OCRProcessingError) as context:
            run_ocr(self.doc, lang='eng')

        # First page should have text, second page should be None due to error
        self.assertEqual(self.doc.pages[0].text, "Success text")
        self.assertIsNone(self.doc.pages[1].text)
        self.assertIn("page 1", str(context.exception))


class TestOCRIntegration(unittest.TestCase):
    def setUp(self):
        """Set up integration test data"""
        self.img = Image.new('RGB', (200, 80), color='white')
        draw = ImageDraw.Draw(self.img)
        draw.text((10, 30), "Integration test", fill='black')

        self.doc = Document(file_path='integration.png', page_num=1)
        self.doc.add_page(Page(page_idx=0, img=self.img))

    def test_ocr_pipeline_extracts_text(self):
        """Integration test for complete OCR pipeline"""
        result = run_ocr(self.doc, lang='eng')
        text = result.pages[0].text.lower()
        # Check if either word appears in the result (OCR might not be perfect)
        self.assertTrue(any(word in text for word in ['integration', 'test']))

    def test_ocr_pipeline_multiple_pages(self):
        """Integration test for multiple pages"""
        doc = Document(file_path='multi_page.pdf', page_num=3)

        # Create multiple pages with different text
        for i in range(3):
            img = Image.new('RGB', (200, 100), color='white')
            draw = ImageDraw.Draw(img)
            draw.text((10, 40), f"Page {i+1}", fill='black')
            doc.add_page(Page(page_idx=i, img=img))

        result = run_ocr(doc, lang='eng')
        self.assertEqual(len(result.pages), 3)
        for i, page in enumerate(result.pages):
            self.assertIsInstance(page.text, str)
            # OCR might not be perfect, but text should not be empty
            self.assertTrue(len(page.text.strip()) > 0)


class TestOCRExceptions(unittest.TestCase):
    """Test cases for custom OCR exceptions"""

    def test_ocr_base_error_inheritance(self):
        """Test that all custom exceptions inherit from OCRBaseError"""
        self.assertTrue(issubclass(OCRImageNotFoundError, OCRBaseError))
        self.assertTrue(issubclass(OCRProcessingError, OCRBaseError))
        self.assertTrue(issubclass(OCRLanguageNotSupportedError, OCRBaseError))

    def test_ocr_image_not_found_error(self):
        """Test OCRImageNotFoundError with path"""
        error = OCRImageNotFoundError("test_path.jpg")
        self.assertEqual(error.path, "test_path.jpg")
        self.assertIn("test_path.jpg", str(error))

    def test_ocr_language_not_supported_error(self):
        """Test OCRLanguageNotSupportedError with language"""
        error = OCRLanguageNotSupportedError("invalid_lang")
        self.assertEqual(error.lang, "invalid_lang")
        self.assertIn("invalid_lang", str(error))

    def test_ocr_processing_error_default_message(self):
        """Test OCRProcessingError with default message"""
        error = OCRProcessingError()
        self.assertEqual(str(error), "Error during OCR processing")

    def test_ocr_processing_error_custom_message(self):
        """Test OCRProcessingError with custom message"""
        error = OCRProcessingError("Custom error message")
        self.assertEqual(str(error), "Custom error message")

    def test_exception_hierarchy(self):
        """Test that custom exceptions form a proper hierarchy"""
        # Test that specific exceptions are more specific than base
        self.assertNotEqual(OCRImageNotFoundError, OCRProcessingError)
        self.assertNotEqual(OCRImageNotFoundError, OCRLanguageNotSupportedError)

        # Test instance checks
        image_error = OCRImageNotFoundError("test.jpg")
        self.assertIsInstance(image_error, OCRBaseError)
        self.assertIsInstance(image_error, OCRImageNotFoundError)


class TestOCRPerformance(unittest.TestCase):
    """Performance and edge case tests"""

    def test_preprocess_image_large_image(self):
        """Test preprocessing with a larger image"""
        large_img = Image.new('RGB', (2000, 2000), color='white')
        draw = ImageDraw.Draw(large_img)
        draw.text((100, 100), "Large image test", fill='black')

        # This should not raise an exception
        processed = preprocess_image(large_img)
        self.assertIsInstance(processed, Image.Image)
        self.assertEqual(processed.size, (2000, 2000))

    def test_run_ocr_document_with_many_pages(self):
        """Test OCR with a document containing many pages"""
        doc = Document(file_path='many_pages.pdf', page_num=10)

        for i in range(10):
            img = Image.new('RGB', (100, 100), color='white')
            doc.add_page(Page(page_idx=i, img=img))

        result = run_ocr(doc, lang='eng')
        self.assertEqual(len(result.pages), 10)
        for page in result.pages:
            self.assertIsInstance(page.text, str)

    def test_extract_text_different_languages(self):
        """Test that different languages can be specified"""
        img = Image.new('RGB', (200, 100), color='white')
        draw = ImageDraw.Draw(img)
        draw.text((10, 40), "Test", fill='black')

        # This should not raise an exception for supported languages
        # Note: We mock the language check to avoid dependency on installed languages
        with patch('ocr_utils.pytesseract.get_languages') as mock_get_langs:
            mock_get_langs.return_value = ['eng', 'spa', 'fra']
            for lang in ['eng', 'spa']:
                try:
                    text = extract_text_from_image(img, lang=lang)
                    self.assertIsInstance(text, str)
                except OCRLanguageNotSupportedError:
                    # This is acceptable if the language isn't supported in test env
                    pass


if __name__ == '__main__':
    # Run tests with verbose output
    unittest.main(verbosity=2)