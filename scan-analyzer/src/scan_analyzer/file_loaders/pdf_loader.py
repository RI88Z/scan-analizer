from .register import LoadersRegister
from .base import FileLoader
from .models import Document, Page
from .exceptions import FailedToLoadFile
from PIL import Image
import fitz
import io


@LoadersRegister.register(['pdf'])
class PDFLoader(FileLoader):
    DPI = 300

    def load(self, file_path):
        try:
            doc = fitz.open(file_path)

            document = Document(
                file_path=file_path
            )

            for idx, doc_page in enumerate(doc, 1):
                text = doc_page.get_text()
                text = text if text else None # set to None if not text loaded, so that we know it was not processed by OCR yet

                pix = doc_page.get_pixmap(dpi=self.DPI)

                img_data = pix.tobytes("png")
                img = Image.open(io.BytesIO(img_data))

                page = Page(
                    page_idx=idx,
                    text=text,
                    img=img
                )
                document.add_page(page)

            doc.close()
            return document

        except Exception as e:
            try:
                doc.close()
            except:
                pass
            raise FailedToLoadFile(file_path, e)
