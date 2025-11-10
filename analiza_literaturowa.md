# Etap 2

## Prototyp
Prototyp znajduje się w repozytorium gitlab, na branchu 5 - commit #1916eb12

## Analiza Literaturowa
Poniższa tabela przedstawia analizę literaturową uzasadniającą wybór narzędzi i technologii w projekcie aplikacji do odczytywania tekstu ze skanów
|  Źródło  | Opis | Komentarz |
|----------|----------|----------|
| https://www.beam.cloud/blog/best-ocr-models | Wybór narzędzia OCR | Wybrany przez nas tesseract, jest dostępna biblioteką python, oferująca najlepszą w porównaniu z innymi dostępnymi rozwiązaniami jakość rozpoznawania tekstu|
| https://medium.com/featurepreneur/why-fastapi-69fb172756b7 | Wybór fastAPI jako web frameworku | Zdecydowaliśmy się na wybór fastapi, ze względu na to, że jest to nowoczesne rozwiązanie oraz idealnie wpisze się w nasze potrzeby prostego api do komunikacji między poszczególnymi modułami aplikacji  |
| https://ai.google.dev/gemini-api/docs | Wybór API AI | Gemini przekonuje nas wysokim limitem darmowego tieru, co pozwoli na wykorzystanie go przy zerowych kosztach |
|https://www.linguise.com/pl/blog/przewodnik/jaka-jest-alternatywa-dla-tlumacza-google-do-tlumaczenia-stron-internetowych/  |  Wybór narzędzia do tłumaczenia  |   Wybór Google Translate jest spowodowany szerokim spektrum dostępnych języków, dodatkowo jest darmowy. Umożliwiamy również wybór DeepL, który czasami pozwala na dokładniejsze tłumaczenie, tyle że obsługuje mniejszą ilość języków |
| https://react.dev/ | Frontend UI | React - Popularny, duża społeczność, dobra znajmość z naszej strony|

## Wnioski
Analiza literaturowa wskazuje, że proponowane rozwiązania są aktualne technologicznie i mają uzasadnienie w literaturze. Największe znaczenie dla sukcesu projektu mają:

- dobór silnika OCR i dobre przygotowanie wejścia,

- stworzenie przyjaznego i prostego do użytkowania frontendu,

- zapewnienie elastyczności w tłumaczeniu i przetwarzaniu danych użytkownika.



## Środowisko Eksperymentalne

Uruchomienie aplikacji następuje przez polecenia: w terminalu 1 *docker-compose up*, w terminalu 2: *npm start*
Uruchamiamy backend w kontenerze dockerowym, w celu zapewnienia jednakowego działania w każdym środowisku