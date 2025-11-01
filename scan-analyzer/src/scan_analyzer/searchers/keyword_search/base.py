from abc import ABC, abstractmethod

class TextSearcher(ABC):

    @abstractmethod
    def search(self, search_phrase, text):
        pass