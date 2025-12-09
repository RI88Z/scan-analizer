from ..file_loaders.models import Document, Page
from .ocr_utils import extract_text_from_image
from .exceptions import OCRProcessingError


def run_ocr(document: Document, lang: str = "eng") -> Document:
    """
    Processes all pages in a document through OCR.
    Completes the `text` field in Page objects.
    Does not overwrite existing text.
    Raises OCRProcessingError exceptions if problems occur.
    """
    if not isinstance(document, Document):
        raise OCRProcessingError("The passed object is not of type Document.")

    for page in document.pages:
        if page.text is None:
            try:
                recognized_text = extract_text_from_image(page.img, lang)
                page.text = recognized_text
            except Exception as e:
                raise OCRProcessingError(f"OCR error for page {page.page_idx}: {str(e)}")

    return document
