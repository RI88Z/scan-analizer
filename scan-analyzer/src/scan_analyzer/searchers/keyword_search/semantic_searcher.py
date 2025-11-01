from .base import TextSearcher
from .text_match import TextMatch
from .language_config import LANGUAGE_MODELS
from .exceptions import UnsupportedSemanticSearcherLanguage
import spacy



class SemanticSearcher(TextSearcher):
    def __init__(self, lang):
        self.lang = lang

        model = LANGUAGE_MODELS.get(lang)
        if model is None:
            raise UnsupportedSemanticSearcherLanguage(lang)
        
        self.nlp = spacy.load(model, disable=["parser", "ner", "lemmatizer"])

    def search(self, search_phrase, text, window_buffer_size, threshold=0.7):
        if window_buffer_size < 0:
            raise ValueError("Window buffer size cannot be negative")
        
        phrase_doc = self.nlp(search_phrase)
        text_doc = self.nlp(text)

        phrase_tokens = [token for token in phrase_doc if not token.is_punct and not token.is_space]
        text_tokens = [token for token in text_doc if not token.is_punct and not token.is_space]
        
        window_size = len(phrase_tokens) + window_buffer_size
        
        if not text_tokens or window_size > len(text_tokens):
            return []

        matches = []
        if window_size == 1:
            phrase_token = phrase_doc[0]

            for token in text_tokens:
                similarity = phrase_token.similarity(token)

                if similarity >= threshold:
                    text_match = TextMatch(
                        start=token.idx,
                        end=token.idx + len(token.text),
                        search_phrase=search_phrase,
                        match_phrase=token.text
                    )
                    matches.append(text_match)
        else:
            for i in range(len(text_tokens) - window_size + 1):
                window_tokens = text_tokens[i:i + window_size]
                window_span = text_doc[window_tokens[0].i:window_tokens[-1].i + 1]
                similarity = phrase_doc.similarity(window_span)
                
                if similarity >= threshold:
                    text_match = TextMatch(
                        start=window_tokens[0].idx,
                        end=window_tokens[-1].idx + len(window_tokens[-1].text),
                        search_phrase=search_phrase,
                        match_phrase=window_span.text
                    )
                    matches.append(text_match)

        return matches

