import React from "react";
import Card from "../components/Card";
import Header from "../components/Header";

export default function Settings(){
  return (
    <div style={{padding:28, minHeight:"70vh"}}>
      <div style={{maxWidth:900, margin:"0 auto"}}>
        <Card>
          <Header title="Ustawienia" subtitle="Konfiguracja OCR i preferencje"/>
          <div style={{marginTop:8, color:"var(--muted)"}}>
            <p>Na tym etapie możesz dodać opcje, takie jak:</p>
            <ul style={{marginTop:8}}>
              <li>Domyślny język OCR (PL / EN)</li>
              <li>DPI renderowania PDF</li>
              <li>Opcje cache</li>
            </ul>
            <p style={{marginTop:10}}>Te ustawienia będą wpływać na wywołania backendu OCR.</p>
          </div>
        </Card>
      </div>
    </div>
  );
}
