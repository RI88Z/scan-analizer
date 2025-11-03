class OCRBaseError(Exception):
    pass


class OCRImageNotFoundError(OCRBaseError):
    def __init__(self, path: str):
        super().__init__(f"Could not find an image or could not open it: {path}")
        self.path = path


class OCRProcessingError(OCRBaseError):
    def __init__(self, message: str = "Error during OCR processing"):
        super().__init__(message)


class OCRLanguageNotSupportedError(OCRBaseError):
    def __init__(self, lang: str):
        super().__init__(f"OCR language '{lang}' is not supported.")
        self.lang = lang
