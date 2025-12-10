from dataclasses import dataclass, field
from PIL import Image
from typing import List
import uuid

@dataclass
class Page:
    page_idx: int
    img: Image
    text: str | None = None

@dataclass
class Document:
    file_path: str
    page_num: int = 0
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    pages: List[Page] = field(default_factory=list)
    language: str | None = None
    ocr_language_used: str | None = None

    def add_page(self, new_page):
        self.pages.append(new_page)
        self.page_num +=1