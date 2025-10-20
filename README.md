# Design Proposal - Narzędzie do przeszukiwania skanów

**Zespół:**
- Aleksander Paliwoda
- Krzysztof Wyrzykowski
- Piotr Gierżatowicz-Sierpień

---

## Funkcjonalności

Aplikacja będzie umożliwiać:

- Wczytanie katalogu lub zestawu plików (obrazy lub pliki PDF) - do 5 obrazów lub 10 stron
- Przerabianie obrazów za pomocą OCR w celu rozpoznania tekstu
- Ekstrahowanie tekstu z plików PDF
- Przeszukiwanie znalezionego tekstu (słowa kluczowe, odpowiedzi na pytania w języku naturalnym)
- Zapisywanie informacji o tekście znalezionym/wyekstrahowanym z plików (caching)
- Tłumaczenie wyodrębnionego tekstu na wybrany język

---

## Harmonogram

**Tydzień 1 (22-27.X)**  
Przygotowanie środowiska i repozytorium, dogłębniejszy research, przygotowanie kontenera Dockerowego do developmentu. Przygotowanie pipeline’u CI/CD.

**Tydzień 2 (28.X - 3.XI)**  
Moduł wczytywania katalogu/plików (PDF, JPG, PNG).

**Tydzień 3 (4-10.XI)**  
Integracja narzędzia OCR. Funkcjonalny prototyp.

**Tydzień 4 (11-17.XI)**  
Walidacja i normalizacja danych wejściowych, testowanie modułu wczytywania i rozpoznawania tekstu.

**Tydzień 5 (18-24.XI)**  
Tydzień kolokwiów - przerwa w pracach.

**Tydzień 6 (25.XI - 1.XII)**  
Moduł wyszukiwania tekstu + podłączenie do API Gemini.

**Tydzień 7 (2-8.XII)**  
Moduł tłumaczenia tekstu + podłączenie do API Google Translate/tłumacza DeepL.

**Tydzień 8 (9-15.XII)**  
Integracja backend-frontend. Webowy interfejs użytkownika.

**Tydzień 9 (16-22.XII)**  
Kontynuacja integracji backend-frontend. Webowy interfejs użytkownika. Wprowadzenie narzędzi do monitorowania aplikacji.

**Tydzień 10 (23-29.XII)**  
Przerwa świąteczna.

**Tydzień 11 (30.XII - 5.I)**  
Testowanie, poprawki błędów, dokumentacja techniczna i użytkowa.

**Tydzień 12 (6-17.I)**  
Finalna wersja aplikacji.

---

## Stack technologiczny

- **Backend:** Python (FastAPI)
- **OCR:** Tesseract
- **PDF:** PyMuPDF
- **Baza danych:** PostgreSQL
- **Frontend:** React
- **Cache:** Redis / JSON

---

## Zakres eksperymentów

- Wybór odpowiedniego narzędzia OCR

---

## Zakres testów

**1. Testy dla różnej jakości skanów:**
- Wyłącznie z warstwą tekstową
- Warstwa tekstowa i obrazowa
- Tylko obraz

**2. Testy dla języków:**
- Język polski
- Język angielski

**3. Rozmiar pliku:**
- Jeden akapit
- Jedna strona
- Minimum 3 strony

**4. Odczytywanie tabel**

---

## Bibliografia

1. https://www.arcus.pl/2023/07/26/ocr-co-to-jest-i-jak-dziala/  
   OCR (Optical Character Recognition) to optyczne rozpoznawanie znaków. Umożliwia cyfryzację tekstu z obrazów oraz dokumentów. Przetwarzanie odbywa się na serwerach w chmurze, więc nie trzeba instalować żadnego oprogramowania.

2. https://dokodu.it/blog/przetwarzanie-danych-tekstowych-w-pythonie-wprowadzenie-do-nlp  
   NLP (Przetwarzanie języka naturalnego). Istnieją biblioteki do NLP: NLTK (tokenizacja - można za jej pomocą usprawnić wyszukiwanie, tagowanie części mowy oraz analiza składniowa) oraz spaCy (lematyzacja - redukcja wyrazów do ich podstawowej formy, analiza zależności, Entity Recognition).

3. https://turbotlumaczenia.pl/blog/jaki-jest-najlepszy-translator-online-tlumacz-google-deepl-czy-inny/  
   https://nativewriter.pl/deeol-czy-google-translate/  
   Tłumacz Google (w naszym przypadku Google Translate API) ma problemy z tłumaczeniem bardziej specjalistycznych tekstów. Ponadto nie rozumie szerszego kontekstu - oba te aspekty są ważne przy tłumaczeniu skanów. Wersja darmowa DeepL ma ograniczenia wyrazów. Dlatego warto byłoby dodać możliwość wyboru narzędzia do tłumaczenia. Ponadto nasza aplikacja mogłaby się stać ważnym uzupełnieniem DeepL, które nie radzi sobie dobrze z odczytywaniem niewyraźnych tekstów.

4. https://ai.google.dev/gemini-api/docs/rate-limits?hl=pl  
   Limity darmowego tieru Gemini API są na tyle wysokie, że prędkość tłumaczenia OCR nie sprawi, że będziemy przez nie ograniczani.

5. https://www.beam.cloud/blog/best-ocr-models  
   Wybór narzędzia OCR - w projekcie do drukowanych dokumentów dobrze sprawdza się Tesseract.

6. https://developer.mozilla.org/en-US/docs/Web/API/IndexedDB_API  
   Możliwość przechowywania większych plików nawet po odświeżeniu przeglądarki.

7. https://developer.mozilla.org/en-US/docs/Web/API/Window/sessionStorage  
   Będziemy przechowywać pliki w sessionStorage, żeby umożliwić m.in. podgląd dodanych plików w czasie jednej sesji użytkownika. Dzięki temu unikniemy potrzeby przechowywania na stałe wszystkich danych wprowadzanych do aplikacji.
