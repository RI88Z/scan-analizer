import spacy
from spacy.matcher import PhraseMatcher

test1 = {
    'text': """
Mieszkam w mieście Warszawa.
Uważam, że Warszawa jest piękna.
To miasto to moje miejsce na Ziemii.
Warszawa to najpiękniejsze miasto w Polsce.
Urząd miasta Warszawa podejmuj same dobre decyzje.
""",
    'phrases': [
        "miasto Warszawa"
    ]
}

test2 = {
    'text': """
Terminy spotkań z rodzicami zostaną podane w przyszłym tygodniu.
W ciągu roku szkolnego odbędzie się pięć spotkań z rodzicami.
Dzisiejsze spotkanie z rodzicami zostało odwołane.
Spotkania ze wszystkimi rodzicami są bardzo ważne.
""",
    'phrases': [
        "spotkanie z rodzicami"
    ]
}

test = test2
text = test['text']
phrases = test['phrases']

nlp = spacy.load("pl_core_news_sm", disable=["parser", "ner"])
matcher = PhraseMatcher(nlp.vocab, attr="LEMMA")

phrase_patterns = [nlp(phrase) for phrase in phrases]
matcher.add("Phrases", phrase_patterns)

doc = nlp(text)

# POPRAWKA: lemma_ zamiast lemma
lemmas = [token.lemma_ for token in doc if not token.is_punct and not token.is_space]
#                     ^ Z PODKREŚLNIKIEM!

print("LEMMATIZED TEXT\n")
print(" ".join(lemmas))
print()

# Similarity test
for phrase_doc in phrase_patterns:
    print(f"===== Fraza: {phrase_doc.text} =====")
    for token in doc:
        if not token.is_punct and not token.is_space:
            # Porównaj similarity phrase_doc z tokenem
            sim = phrase_doc.similarity(token)
            print(f"\t'{phrase_doc.text}' ~ '{token.text}' (lemat: {token.lemma_}): {sim:.3f}")
    print()

# Matches
matches = matcher(doc)
print(f"Znaleziono {len(matches)} dopasowań:")
for match_id, start, end in matches:
    span = doc[start:end]
    print(f"  → '{span.text}'")