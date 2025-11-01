from .register import LoadersRegister
from .base import FileLoader
from .models import Document, Page
from .exceptions import FailedToLoadFile
from PIL import Image
import fitz
import io


@LoadersRegister.register(['jpg', 'jpeg', 'png', 'tiff', 'tif', 'bmp'])        
class ImageLoader(FileLoader):

    def load(self, file_path):
        try:
            img = Image.open(file_path)
            # Convert to RGB if needed to ensure consistent color space
            if img.mode not in ('RGB', 'L'):
                img = img.convert('RGB')
            page = Page(
                page_idx=1,
                img=img
            )
            document = Document(
                file_path=file_path,
                page_num=1,
                pages=[page]
            )
            return document
        
        except Exception as e:
            raise FailedToLoadFile(file_path, e)
