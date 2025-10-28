import React from "react";
import Card from "../components/Card";
import Header from "../components/Header";

export default function About(){
  return (
    <div style={{padding:28, minHeight:"70vh"}}>
      <div style={{maxWidth:900, margin:"0 auto"}}>
        <Card>
          <Header title="O aplikacji" subtitle="Prototyp narzędzia do odczytu i przeszukiwania skanów."/>
          <p style={{color:"var(--muted)", marginTop:8}}>
            Ten interfejs to prototyp: pozwala na wczytywanie plików, podgląd stron i symulowane rozpoznawanie OCR.
            Po stronie backendu możesz podłączyć Tesseract / Google OCR / inny serwis — frontend jest gotowy do integracji.
          </p>

          <div style={{marginTop:12, display:"flex", gap:12}}>
            <div style={{flex:1}}>
              <div style={{fontWeight:700, color:"var(--color-neon-blue)"}}>Funkcje</div>
              <ul style={{color:"var(--muted)", marginTop:8}}>
                <li>Upload obrazów / PDF</li>
                <li>Listowanie stron</li>
                <li>Podgląd obrazu + edycja rozpoznanego tekstu</li>
                <li>Pobieranie rozpoznanego tekstu</li>
              </ul>
            </div>
            <div style={{flex:1}}>
              <div style={{fontWeight:700, color:"var(--color-neon-blue)"}}>Jak to działa</div>
              <p style={{color:"var(--muted)", marginTop:8}}>
                Frontend tworzy obiekt dokumentu w pamięci (lista stron). W prawdziwej aplikacji każdy plik stronę wysyła się
                do backendu (FastAPI) który uruchamia OCR i zwraca tekst.
              </p>
            </div>
          </div>
        </Card>
      </div>
    </div>
  );
}
