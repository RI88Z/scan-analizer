# Design Proposal - Narzędzie do przeszukiwania skanów

**Zespół:**
- Aleksander Paliwoda
- Krzysztof Wyrzykowski
- Piotr Gierżatowicz-Sierpień

## Cel projektu

Nasza aplikacja jest narzędziem do przeszukiwania skanów. Umożliwia odczyt tekstu oraz dostarcza narzędzia pracy z tekstem. 

## Instrukcja uruchomienia
```
git clone https://gitlab-stud.elka.pw.edu.pl/kwyrzyk1/zprp-06-skany
cd zprp-06-skany/scan-analyzer
docker-compose up
```
---

## Stack technologiczny
- **Backend:** Python (FastAPI)
- **OCR:** Tesseract
- **PDF:** PyMuPDF
- **Baza danych:** PostgreSQL
- **Frontend:** React

## Interfejs aplikacji

### Ekran startowy
![](img/image.webp)

### Widok po przesłaniu pliku
![](img/projekt.webp)

Funkcjonalności
- Wczytanie pliku/plików w formacie PDF, .png, .jpg
- Odczyt warstwy tekstowej w plikach PDF
- Odczyt tekstu z obrazu w plikach nie posiadających warstwy tekstowej
- Przeszukiwanie dokładne odczytanego tekstu (exact search)
- Przeszukiwanie semantyczny tekstu z wykorzystanie podobieństwa semantycznego tekstu
- Wyszukanie odpowiedzi w odczytanym tekści na pytania zadane w języku naturalnym (RAG)
- Przechowywanie plików sesji użytkownika w bazie danych
- Tłumaczenie wyodrębnionego tekstu na wybrany język z wykorzystaniem Google Translate lub DeepL
