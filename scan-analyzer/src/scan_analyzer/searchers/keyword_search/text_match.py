from dataclasses import dataclass


@dataclass
class TextMatch:
    start: int
    end: int
    search_phrase: str
    match_phrase: str

    def is_exact(self):
        return self.search_phrase == self.match_phrase

    def __eq__(self, other):
        if not isinstance(other, TextMatch):
            return False
        return (self.start == other.start and
                self.end == other.end and
                self.search_phrase == other.search_phrase and
                self.match_phrase == other.match_phrase)

