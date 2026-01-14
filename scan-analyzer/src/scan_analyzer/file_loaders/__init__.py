from pathlib import Path

from .register import LoadersRegister
from .models import Document, Page
from .exceptions import FailedToLoadFile, MultipleExtensionLoaders, UnhandledFileExtension
from .base import FileLoader
from .pdf_loader import PDFLoader
from .image_loader import ImageLoader


def load_file(path: str) -> Document:
    ext = Path(path).suffix.lstrip(".").lower()
    loader_cls = LoadersRegister.get_loader(ext)
    if loader_cls is None:
        raise UnhandledFileExtension(ext)
    loader: FileLoader = loader_cls()
    return loader.load(path)

__all__ = ["LoadersRegister", "FileLoader", "PDFLoader", "ImageLoader", "load_file", "Document", "Page", "FailedToLoadFile", "MultipleExtensionLoaders", "UnhandledFileExtension"]