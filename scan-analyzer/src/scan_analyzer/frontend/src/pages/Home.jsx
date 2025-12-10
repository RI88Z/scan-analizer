import React, { useState } from "react";
import FileUpload from "../components/FileUpload";
import DocumentList from "../components/DocumentList";
import PageViewer from "../components/PageViewer";
import SearchSection from "../components/SearchSection";
import AIAssistantSection from "../components/AIAssistantSection";
import TranslateSection from "../components/TranslateSection";

export default function Home(){
  const [documents, setDocuments] = useState([]);
  const [selectedDocIndex, setSelectedDocIndex] = useState(0);
  const [selectedPageIndex, setSelectedPageIndex] = useState(0);
  const [selectedText, setSelectedText] = useState("");
  const [searchMatches, setSearchMatches] = useState({});

  const handleDocumentsReady = (docs) => {
    setDocuments(docs);
    setSelectedDocIndex(0);
    setSelectedPageIndex(0);
  };

  const handleSelectDocument = (docIdx) => {
    setSelectedDocIndex(docIdx);
    setSelectedPageIndex(0); // Reset to first page when changing document
  };

  const handleSelectPage = (pageIdx) => {
    setSelectedPageIndex(pageIdx);
  };

  const handleUpdateText = (document_id, page_idx, newText) => {
    setDocuments(prev => {
      return prev.map(doc => {
        // Only update the specific document
        if (doc.document_id !== document_id) return doc;

        // Find the page in this document
        const pageIndex = doc.pages.findIndex(p => p.page_idx === page_idx);
        if (pageIndex === -1) return doc;

        // Update the page text
        const updatedPages = [...doc.pages];
        updatedPages[pageIndex] = { ...updatedPages[pageIndex], text: newText };

        return { ...doc, pages: updatedPages };
      });
    });
  };

  const handleDownloadText = (page_idx) => {
    // Find the page across all documents
    for (const doc of documents) {
      const page = doc.pages.find(p => p.page_idx === page_idx);
      if (page) {
        const blob = new Blob([page.text || ""], {type: "text/plain;charset=utf-8"});
        const url = URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = `${page.file.name.replace(/\.[^/.]+$/, "")}_page${page_idx}.txt`;
        a.click();
        URL.revokeObjectURL(url);
        return;
      }
    }
  };

  const handleTextSelect = (e) => {
    const textarea = e.target;
    const start = textarea.selectionStart;
    const end = textarea.selectionEnd;
    const selectedText = textarea.value.substring(start, end);
    setSelectedText(selectedText);
  };

  const clearSelectedText = () => {
    setSelectedText("");
  };

  const currentDocument = documents[selectedDocIndex];
  const currentPage = currentDocument?.pages?.[selectedPageIndex];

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
            <FileUpload onDocumentReady={handleDocumentsReady} />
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
          <DocumentList
            documents={documents}
            selectedIndex={selectedDocIndex}
            onSelect={handleSelectDocument}
          />
        </div>

        <SearchSection
          documents={documents}
          selectedDocIndex={selectedDocIndex}
          selectedPageIndex={selectedPageIndex}
          onSelectDocument={handleSelectDocument}
          onSelectPage={handleSelectPage}
          onSearchResults={setSearchMatches}
        />

        <AIAssistantSection documents={documents} />

        <TranslateSection selectedText={selectedText} onClearSelection={clearSelectedText} />
      </div>

      <div>
        <PageViewer
          key={`${selectedDocIndex}-${selectedPageIndex}`}
          page={currentPage}
          onUpdateText={handleUpdateText}
          onDownloadText={handleDownloadText}
          onTextSelect={handleTextSelect}
          matches={searchMatches[`${selectedDocIndex}-${selectedPageIndex}`] || []}
          onPageChange={handleSelectPage}
          totalPages={currentDocument?.pages?.length || 0}
          currentIndex={selectedPageIndex}
        />
      </div>
    </div>
  );
}
