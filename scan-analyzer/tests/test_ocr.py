import unittest
import tempfile
import os
from PIL import Image, ImageDraw
from pathlib import Path
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../src/scan_analyzer/')))

from ocr import extract_text_from_image, preprocess_image, run_ocr
from file_loaders import Document, Page


class TestOCRUtils(unittest.TestCase):
    def setUp(self):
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
        img = Image.open(self.img_path)
        processed = preprocess_image(img)
        self.assertIsInstance(processed, Image.Image)
        self.assertEqual(processed.mode, 'L')

    def test_extract_text_from_image_returns_string(self):
        img = Image.open(self.img_path)
        text = extract_text_from_image(img, lang='eng')
        self.assertIsInstance(text, str)

    def test_extract_text_from_blank_image_returns_empty_string(self):
        blank_img = Image.new('RGB', (200, 100), color='white')
        text = extract_text_from_image(blank_img, lang='eng')
        self.assertEqual(text.strip(), '')


class TestOCRProcessor(unittest.TestCase):
    def setUp(self):
        self.doc = Document(file_path='dummy.pdf', page_num=2)

        img1 = Image.new('RGB', (200, 100), color='white')
        draw = ImageDraw.Draw(img1)
        draw.text((10, 40), "Hello OCR", fill='black')

        img2 = Image.new('RGB', (200, 100), color='white')

        self.doc.add_page(Page(page_idx=0, img=img1))
        self.doc.add_page(Page(page_idx=1, img=img2))

    def test_run_ocr_updates_page_text(self):
        result_doc = run_ocr(self.doc, lang='eng')
        self.assertEqual(len(result_doc.pages), 2)
        for page in result_doc.pages:
            self.assertIsInstance(page.text, str)

    def test_run_ocr_does_not_overwrite_existing_text(self):
        self.doc.pages[0].text = "ALREADY SET"
        result_doc = run_ocr(self.doc, lang='eng')
        self.assertEqual(result_doc.pages[0].text, "ALREADY SET")

    def test_run_ocr_handles_empty_document(self):
        empty_doc = Document(file_path='empty.pdf', page_num=0)
        result_doc = run_ocr(empty_doc, lang='eng')
        self.assertEqual(result_doc.page_num, 0)
        self.assertEqual(len(result_doc.pages), 0)


class TestOCRIntegration(unittest.TestCase):
    def setUp(self):
        self.img = Image.new('RGB', (200, 80), color='white')
        draw = ImageDraw.Draw(self.img)
        draw.text((10, 30), "Integration test", fill='black')

        self.doc = Document(file_path='integration.png', page_num=1)
        self.doc.add_page(Page(page_idx=0, img=self.img))

    def test_ocr_pipeline_extracts_text(self):
        result = run_ocr(self.doc, lang='eng')
        text = result.pages[0].text.lower()
        self.assertTrue(any(word in text for word in ['integration', 'test']))


if __name__ == '__main__':
    unittest.main()
