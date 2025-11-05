import React, { useState } from "react";
import FileUpload from "../components/FileUpload";
import PageList from "../components/PageList";
import PageViewer from "../components/PageViewer";
import SearchSection from "../components/SearchSection";
import TranslateSection from "../components/TranslateSection";

export default function Home(){
  const [document, setDocument] = useState(null);
  const [selected, setSelected] = useState(0);
  const [selectedText, setSelectedText] = useState("");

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
    a.download = `${p.file.name.replace(/\.[^/.]+$/, "")}.txt`;
    a.click();
    URL.revokeObjectURL(url);
  };

  // This function will be called when text is selected in the textarea
  const handleTextSelect = (e) => {
    const textarea = e.target;
    const start = textarea.selectionStart;
    const end = textarea.selectionEnd;
    const selectedText = textarea.value.substring(start, end);
    setSelectedText(selectedText);
  };

  // Function to clear selected text
  const clearSelectedText = () => {
    setSelectedText("");
  };

  return (
    <div className="container">
      <div>
        <div className="card">
          <div style={{display:"flex", justifyContent:"space-between", alignItems:"center"}}>
            <div>
              <div className="title">Upload & OCR</div>
              <div style={{color:"var(--text-secondary)", fontSize:13}}>Upload files, select pages, and use Recognize for OCR.</div>
            </div>
          </div>

          <div style={{marginTop:12}}>
            <FileUpload onDocumentReady={handleDocumentReady} />
          </div>

          <div style={{marginTop:14}}>
            <div style={{fontSize:13, color:"var(--text-secondary)"}}>Quick Tips:</div>
            <ul style={{marginTop:8, color:"var(--text-secondary)", fontSize:13, lineHeight:1.5}}>
              <li>Best OCR results with clear, high-quality scans.</li>
              <li>PDF files are displayed as embed (if browser supports).</li>
              <li>After recognition, you can edit the result and download as .txt.</li>
              <li>Select text in the editor to use the translation feature.</li>
            </ul>
          </div>
        </div>

        <div style={{marginTop:12}}>
          <PageList pages={document?.pages || []} selectedIndex={selected} onSelect={handleSelect} />
        </div>

        <SearchSection document={document} selectedPage={selected} />
        <TranslateSection selectedText={selectedText} onClearSelection={clearSelectedText} />
      </div>

      <div>
        <PageViewer
          page={document?.pages?.[selected]}
          onUpdateText={handleUpdateText}
          onDownloadText={handleDownloadText}
          onTextSelect={handleTextSelect}
        />
      </div>
    </div>
  );
}