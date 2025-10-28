import pytesseract
from PIL import Image, ImageOps, ImageFilter

def preprocess_image(img: Image.Image) -> Image.Image:
    img = img.convert("L")
    img = ImageOps.invert(img)
    img = img.filter(ImageFilter.SHARPEN)
    return img

def extract_text_from_image(img: Image.Image, lang: str = "pol") -> str:
    processed = preprocess_image(img)
    text = pytesseract.image_to_string(processed, lang=lang)
    return text.strip()
