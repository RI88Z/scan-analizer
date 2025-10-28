import React, { useState } from "react";
import FileUpload from "../components/FileUpload";
import PageList from "../components/PageList";
import PageViewer from "../components/PageViewer";

export default function Home(){
  const [document, setDocument] = useState(null);
  const [selected, setSelected] = useState(0);

  const handleDocumentReady = (doc) => {
    setDocument(doc);
    setSelected(0);
  };

  const handleSelect = (idx) => setSelected(idx);

  const handleUpdateText = (page_idx, newText) => {
    setDocument(prev => {
      if(!prev) return prev;
      const pages = prev.pages.map(p => p.page_idx === page_idx ? {...p, text: newText} : p);
      return {...prev, pages};
    });
  };

  const handleDownloadText = (page_idx) => {
    const p = document.pages.find(pg => pg.page_idx === page_idx);
    if(!p) return;
    const blob = new Blob([p.text || ""], {type: "text/plain;charset=utf-8"});
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `${p.file.name}.txt`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="container">
      <div>
        <div className="card">
          <div style={{display:"flex", justifyContent:"space-between", alignItems:"center"}}>
            <div>
              <div className="title">Upload & OCR</div>
              <div style={{color:"var(--muted)", fontSize:13}}>Wczytaj pliki, wybierz stronę i naciśnij Recognize.</div>
            </div>
          </div>

          <div style={{marginTop:12}}>
            <FileUpload onDocumentReady={handleDocumentReady} />
          </div>

          <div style={{marginTop:14}}>
            <div style={{fontSize:13, color:"var(--muted)"}}>Szybkie wskazówki:</div>
            <ul style={{marginTop:8, color:"var(--muted)", fontSize:13, lineHeight:1.5}}>
              <li>Najlepsze wyniki OCR dla czytelnych, wysokiej jakości skanów.</li>
              <li>Pliki PDF są wyświetlane jako embed (jeśli przeglądarka wspiera).</li>
              <li>Po rozpoznaniu możesz edytować wynik i pobrać go jako .txt.</li>
            </ul>
          </div>
        </div>

        <div style={{marginTop:12}}>
          <PageList pages={document?.pages || []} selectedIndex={selected} onSelect={handleSelect} />
        </div>
      </div>

      <div>
        <PageViewer
          page={document?.pages?.[selected]}
          onUpdateText={handleUpdateText}
          onDownloadText={handleDownloadText}
        />
      </div>
    </div>
  );
}
