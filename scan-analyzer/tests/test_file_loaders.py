import unittest
from unittest.mock import patch, mock_open
import sys
import os
import tempfile
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib.utils import ImageReader
from PIL import Image
import io

# Get the absolute path to the src directory
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../src/scan_analyzer/')))

from file_loaders import LoadersRegister, FileLoader, PDFLoader, ImageLoader, MultipleExtensionLoaders, FailedToLoadFile, load_file, UnhandledFileExtension

class TestLoadersRegister(unittest.TestCase):
    def setUp(self):
        LoadersRegister._register.clear()  # Clear between tests

    def test_register_loader_single_extension(self):
        @LoadersRegister.register('ext')
        class TestLoader(FileLoader):
            def load(self, path):
                return None
            
            @classmethod
            def supported_extensions(cls):
                return ['ext']
            
        
        self.assertIn('ext', LoadersRegister._register.keys())
        self.assertEqual(['ext'], LoadersRegister.get_loader('ext').supported_extensions())
    
    def test_register_loader_multiple_extensions(self):
        @LoadersRegister.register(['png', 'jpg'])
        class TestLoader(FileLoader):
            def load(self, path):
                return None
            
            @classmethod
            def supported_extensions(cls):
                return ['png', 'jpg']
            
        
        self.assertIn('png', LoadersRegister._register.keys())
        self.assertIn('jpg', LoadersRegister._register.keys())

        self.assertIn('png', LoadersRegister.get_loader('png').supported_extensions())
        self.assertIn('jpg', LoadersRegister.get_loader('jpg').supported_extensions())
    
    def test_multiple_loaders_multiple_extension(self):
        @LoadersRegister.register('png')
        class TestLoader1(FileLoader):
            def load(self, path):
                return None

        with self.assertRaises(MultipleExtensionLoaders):
            @LoadersRegister.register('png')
            class TestLoader2(FileLoader):
                def load(self, path):
                    return None


    def test_get_not_registered_extension(self):
        self.assertEqual(None, LoadersRegister.get_loader('docx'))

    def test_extension_not_passed(self):
        with self.assertRaises(TypeError):
            @LoadersRegister.register()
            class TestLoader(FileLoader):
                def load(self, path):
                    return None
    
    def test_empty_extensions_list(self):
        with self.assertRaises(ValueError):
            @LoadersRegister.register([])
            class TestLoader(FileLoader):
                def load(self, path):
                    return None

class TestPDFLoader(unittest.TestCase):
    def setUp(self):
        self.loader = PDFLoader()

        self.text_pdf = tempfile.NamedTemporaryFile(suffix='.pdf', delete=False)
        c = canvas.Canvas(self.text_pdf.name, pagesize=(200, 600))
        c.drawString(10, 520, 'Documenent title')
        c.drawString(10, 480, 'This is first paragraph.')
        c.save()
        self.text_pdf.close()

        img = Image.new('RGB', (100, 100), color='blue')
        img_buffer = io.BytesIO()
        img.save(img_buffer, format='PNG')
        img_buffer.seek(0)

        self.image_pdf = tempfile.NamedTemporaryFile(suffix='.pdf', delete=False)
        c = canvas.Canvas(self.image_pdf.name, pagesize=(200, 600))
        c.drawImage(ImageReader(img_buffer), 0, 0, width=200, height=600)
        c.save()
        self.image_pdf.close()

        img2 = Image.new('RGB', (100, 100), color='red')
        img_buffer2 = io.BytesIO()
        img2.save(img_buffer2, format='PNG')
        img_buffer2.seek(0)

        self.text_and_image_pdf = tempfile.NamedTemporaryFile(suffix='.pdf', delete=False)
        c = canvas.Canvas(self.text_and_image_pdf.name, pagesize=(200, 600))
        c.drawString(10, 520, 'Documenent title')
        c.drawString(10, 480, 'This is first paragraph.')
        c.drawImage(ImageReader(img_buffer2), 0, 0, width=200, height=600)
        c.save()
        self.text_and_image_pdf.close()

        self.three_pages_pdf = tempfile.NamedTemporaryFile(suffix='.pdf', delete=False)
        c = canvas.Canvas(self.three_pages_pdf.name, pagesize=(200, 600))
        colors = [(0, 1.0, 0), (0, 0, 1.0), (1.0, 0, 0)]
        for i, (r, g, b) in enumerate(colors, start=1):
            c.setFillColorRGB(r, g, b)
            c.rect(0, 0, 200, 600, fill=1, stroke=0)
            c.setFillColorRGB(0, 0, 0)
            c.drawString(10, 520, f"This is page {i}")
            c.showPage()
        c.save()
        self.three_pages_pdf.close()

    def tearDown(self):
        for file in [self.text_pdf, self.image_pdf, self.text_and_image_pdf, getattr(self, 'three_pages_pdf', None)]:
            if file is None:
                continue
            try:
                os.unlink(file.name)
            except Exception:
                pass

    def test_load_text_only_pdf(self):
        document = self.loader.load(self.text_pdf.name)
        self.assertEqual(document.page_num, 1)
        page = document.pages[0]
        self.assertEqual('Documenent title\nThis is first paragraph.\n', page.text)
        self._assert_image_not_empty(page.img)


    def test_load_image_pdf(self):
        document = self.loader.load(self.image_pdf.name)
        page = document.pages[0]
        self._assert_image_not_empty(page.img)
        self._assert_dominant_channel(page.img, 2)

    def test_load_text_and_image_pdf(self):
        document = self.loader.load(self.text_and_image_pdf.name)
        page = document.pages[0]
        self._assert_image_not_empty(page.img)
        self._assert_dominant_channel(page.img, 0)
    
    def test_load_three_pages_pdf(self):
        document = self.loader.load(self.three_pages_pdf.name)
        self.assertEqual(document.page_num, 3)
        for i in range(1, 4):
            page = document.pages[i - 1]
            self.assertEqual(f"This is page {i}\n", page.text)
            self._assert_image_not_empty(page.img)
            expected_channel = {1: 1, 2: 2, 3: 0}[i]
            self._assert_dominant_channel(page.img, expected_channel)

    def test_load_nonexistent_file_raises(self):
        not_existing_path = '/not_exist.pdf'

        with self.assertRaises(FailedToLoadFile):
            self.loader.load(not_existing_path)

    def _assert_image_not_empty(self, img: Image.Image):
        self.assertIsInstance(img, Image.Image)
        w, h = img.size
        self.assertGreater(w, 0)
        self.assertGreater(h, 0)
        self.assertIsNotNone(img.getbbox())

    def _assert_dominant_channel(self, img: Image.Image, channel_index: int):
        px = img.convert('RGB').getpixel((img.width // 2, img.height // 2))
        self.assertGreaterEqual(px[channel_index], max(px[(channel_index+1)%3], px[(channel_index+2)%3]))

class TestImageLoader(unittest.TestCase):
    def setUp(self):
        self.loader = ImageLoader()
        self.temp_img = tempfile.NamedTemporaryFile(suffix='.png', delete=False)
        img = Image.new('RGB', (50, 50), color='green')
        img.save(self.temp_img.name)
        self.temp_img.close()

    def tearDown(self):
        try:
            os.unlink(self.temp_img.name)
        except Exception:
            pass

    def test_load_single_image_file(self):
        document = self.loader.load(self.temp_img.name)
        self.assertEqual(document.page_num, 1)
        page = document.pages[0]
        self.assertIsInstance(page.img, Image.Image)
        self.assertIsNotNone(page.img.getbbox())

    def test_load_nonexistent_image_raises(self):
        not_existing_path = '/not_exist.pdf'

        with self.assertRaises(FailedToLoadFile):
            self.loader.load(not_existing_path)

class TestLoadFile(unittest.TestCase):
    def setUp(self):
        # Create test PDF with 3 pages
        self.three_pages_pdf = tempfile.NamedTemporaryFile(suffix='.pdf', delete=False)
        c = canvas.Canvas(self.three_pages_pdf.name, pagesize=(200, 600))
        colors = [(0, 1.0, 0), (0, 0, 1.0), (1.0, 0, 0)]
        for i, (r, g, b) in enumerate(colors, start=1):
            c.setFillColorRGB(r, g, b)
            c.rect(0, 0, 200, 600, fill=1, stroke=0)
            c.setFillColorRGB(0, 0, 0)
            c.drawString(10, 520, f"This is page {i}")
            c.showPage()
        c.save()
        self.three_pages_pdf.close()

        # Create test PNG
        self.temp_img = tempfile.NamedTemporaryFile(suffix='.png', delete=False)
        img = Image.new('RGB', (50, 50), color='green')
        img.save(self.temp_img.name)
        self.temp_img.close()

    def tearDown(self):
        for file in [self.three_pages_pdf, self.temp_img]:
            try:
                os.unlink(file.name)
            except Exception:
                pass

    def test_load_pdf_file(self):
        document = load_file(self.three_pages_pdf.name)
        self.assertEqual(document.page_num, 3)
        for i in range(1, 4):
            page = document.pages[i - 1]
            self.assertEqual(f"This is page {i}\n", page.text)
            self.assertIsInstance(page.img, Image.Image)
            self.assertIsNotNone(page.img.getbbox())

    def test_load_png_file(self):
        document = load_file(self.temp_img.name)
        self.assertEqual(document.page_num, 1)
        page = document.pages[0]
        self.assertIsInstance(page.img, Image.Image)
        self.assertIsNotNone(page.img.getbbox())

    def test_load_unsupported_extension(self):
        xlsx_path = "/tmp/test.xlsx"
        with self.assertRaises(UnhandledFileExtension):
            load_file(xlsx_path)
