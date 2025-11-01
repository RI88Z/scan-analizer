import unittest
import sys
import os
from unittest.mock import patch

# Get the absolute path to the src directory
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../src/scan_analyzer/')))

from searchers.keyword_search import ExactSearcher, SemanticSearcher, TextMatch, UnsupportedSemanticSearcherLanguage

class TestExactSearcher(unittest.TestCase):
    def setUp(self):
        self.searcher = ExactSearcher()
        self.test_text = "The quick brown fox jumps over the lazy dog. The FOX is quick!"

    def test_exact_match_single(self):
        matches = self.searcher.search("fox", self.test_text)
        expected = [TextMatch(start=16, end=19, search_phrase="fox", match_phrase="fox")]
        self.assertEqual(matches, expected)

    def test_exact_match_multiple(self):
        matches = self.searcher.search("quick", self.test_text)
        expected = [
            TextMatch(start=4, end=9, search_phrase="quick", match_phrase="quick"),
            TextMatch(start=56, end=61, search_phrase="quick", match_phrase="quick")
        ]
        self.assertEqual(matches, expected)

    def test_no_match(self):
        matches = self.searcher.search("zebra", self.test_text)
        self.assertEqual(matches, [])

    def test_case_sensitive(self):
        case_sensitive_matches = self.searcher.search("fox", self.test_text)
        non_case_sensitive_matches = self.searcher.search("fox", self.test_text, case_sensitive=False)
        
        case_sensitive_expected = [
            TextMatch(start=16, end=19, search_phrase="fox", match_phrase="fox"),
        ]
        non_case_sensitive_expected = [
            TextMatch(start=16, end=19, search_phrase="fox", match_phrase="fox"),
            TextMatch(start=49, end=52, search_phrase="fox", match_phrase="FOX")
        ]
        
        self.assertEqual(case_sensitive_matches, case_sensitive_expected)
        self.assertEqual(non_case_sensitive_matches, non_case_sensitive_expected)

class TestSemanticSearcher(unittest.TestCase):
    def setUp(self):
        self.searcher = SemanticSearcher('pol')
        self.test_text = """
Python – język programowania wysokiego poziomu ogólnego przeznaczenia. 
Posiada rozbudowany pakiet bibliotek standardowych, którego ideą przewodnią jest czytelność i klarowność kodu źródłowego.
Jego składnia cechuje się przejrzystością i zwięzłością.

Python wspiera różne paradygmaty programowania: obiektowy, imperatywny oraz w mniejszym stopniu funkcyjny.
Posiada w pełni dynamiczny system typów i automatyczne zarządzanie pamięcią, będąc w tym podobnym do języków Perl, Ruby, Scheme czy Tcl.
Podobnie jak inne języki dynamiczne jest często używany jako język skryptowy.
Interpretery Pythona są dostępne na wiele systemów operacyjnych.
"""

    def test_semantic_match_single_token_exact_text(self):
        matches = self.searcher.search("składnia", self.test_text, window_buffer_size=0, threshold=0.7)
        self.assertTrue(len(matches) >= 1)

        expected_match = TextMatch(start=200, end=208, search_phrase="składnia", match_phrase="składnia")
        self.assertIn(expected_match, matches)

    def test_semantic_match_single_token_not_exact_text(self):
        matches = self.searcher.search("Python", self.test_text, window_buffer_size=0, threshold=0.7)
        self.assertTrue(len(matches) >= 1)

        expected_matches = [
            TextMatch(start=1, end=7, search_phrase="Python", match_phrase="Python"),
            TextMatch(start=253, end=259, search_phrase="Python", match_phrase="Python"),
            TextMatch(start=588, end=595, search_phrase="Python", match_phrase="Pythona")
        ]
        for expected in expected_matches:
            self.assertIn(expected, matches)
    
    def test_semantic_match_multiple_tokens_exact_text(self):
        matches = self.searcher.search("dynamiczny system typów", self.test_text, window_buffer_size=0, threshold=0.7)
        self.assertTrue(len(matches) >= 1)
        expected_match = TextMatch(start=376, end=399, search_phrase="dynamiczny system typów", match_phrase="dynamiczny system typów")
        self.assertIn(expected_match, matches)
    
    def test_semantic_match_multiple_tokens_not_exact_text(self):
        matches = self.searcher.search("system Windows", self.test_text, window_buffer_size=0, threshold=0.5)
        self.assertTrue(len(matches) >= 1)
        expected_match = TextMatch(start=617, end=638, search_phrase="system Windows", match_phrase="systemów operacyjnych")
        self.assertIn(expected_match, matches)

    def test_invalid_window_size(self):
        with self.assertRaises(ValueError):
            self.searcher.search("test", self.test_text, window_buffer_size=-1)

    def test_unsupported_language(self):
        with self.assertRaises(UnsupportedSemanticSearcherLanguage):
            SemanticSearcher('xx')