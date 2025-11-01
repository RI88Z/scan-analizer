from .base import TextSearcher
from .text_match import TextMatch
import re


class ExactSearcher(TextSearcher):

    def search(self, search_phrase, text, case_sensitive=True):   
        # if not case_sensitive:
        #     search_phrase = search_phrase.lower()
        #     text = text.lower()
        if case_sensitive:
            match_it = re.finditer(search_phrase, text)
        else:
            match_it = re.finditer(search_phrase, text, re.IGNORECASE)
        
        matches = []
        for match in match_it:
            text_match = TextMatch(
                start=match.start(), 
                end=match.end(), 
                search_phrase=search_phrase,
                match_phrase=text[match.start():match.end()]
                )
            matches.append(text_match)

        return matches
