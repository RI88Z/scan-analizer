import pytesseract
from PIL import Image, ImageOps, ImageFilter, UnidentifiedImageError
from .exceptions import (
    OCRImageNotFoundError,
    OCRProcessingError,
    OCRLanguageNotSupportedError,
)


def preprocess_image(img: Image.Image) -> Image.Image:
    """
    Basic image cleaning before OCR.
    - Converts to grayscale
    - Inverts colors (optional)
    - Sharpens the image
    """
    if not isinstance(img, Image.Image):
        raise OCRImageNotFoundError("<invalid image>")

    img = img.convert("L")
    img = ImageOps.invert(img)
    img = img.filter(ImageFilter.SHARPEN)
    return img


def extract_text_from_image(img: Image.Image, lang: str = "eng") -> str:
    """
    Recognizes text in an image using Tesseract OCR.
    Raises exceptions if problems occur.
    """
    if not isinstance(img, Image.Image):
        raise OCRImageNotFoundError("<invalid image>")

    try:
        available_langs = pytesseract.get_languages(config='')
        if lang not in available_langs:
            raise OCRLanguageNotSupportedError(lang)

        processed_img = preprocess_image(img)
        text = pytesseract.image_to_string(processed_img, lang=lang)
        return text.strip()

    except UnidentifiedImageError:
        raise OCRImageNotFoundError("<unidentified image>")

    except pytesseract.TesseractError as e:
        raise OCRProcessingError(f"Tesseract OCR error: {str(e)}")

    except Exception as e:
        raise OCRProcessingError(f"Unexpected OCR error: {str(e)}")
