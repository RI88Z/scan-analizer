from file_loaders.models import Document
from .ocr_utils import extract_text_from_image

def run_ocr(document: Document, lang: str = "pol") -> Document:
    for page in document.pages:
            recognized_text = extract_text_from_image(page.img, lang)
            page.text = recognized_text
    return document
