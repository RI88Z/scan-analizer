from ..file_loaders.models import Document, Page
from .ocr_utils import extract_text_from_image
from .exceptions import OCRProcessingError
from ..config import get_ocr_code


def run_ocr(document: Document) -> Document:
    """
    Processes all pages in a document through OCR.
    Completes the `text` field in Page objects.
    Does not overwrite existing text.
    Raises OCRProcessingError exceptions if problems occur.
    """

    if not isinstance(document, Document):
        raise OCRProcessingError("The passed object is not of type Document.")

    language_ocr_code = get_ocr_code(document.language)
    
    for page in document.pages:
        if page.text is None or document.ocr_language_used != document.language:
            # Run OCR if not run yet or run using different language
            try:
                recognized_text = extract_text_from_image(page.img, language_ocr_code)
                page.text = recognized_text
            except Exception as e:
                raise OCRProcessingError(f"OCR error for page {page.page_idx}: {str(e)}")
    
    document.ocr_language_used = document.language

    return document
