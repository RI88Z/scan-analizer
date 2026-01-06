import React, { useState, useCallback } from 'react';
import './App.css';
import NavBar from './components/NavBar';
import Footer from './components/Footer';
import FileUpload from './components/FileUpload';
import DocumentList from './components/DocumentList';
import PageViewer from './components/PageViewer';
import SearchSection from './components/SearchSection';
import TranslateSection from './components/TranslateSection';
import AIAssistantSection from './components/AIAssistantSection';


const AVAILABLE_LANGUAGES = [
  { code: "en", name: "English" },
  { code: "pl", name: "Polish" },
  { code: "de", name: "German" },
  { code: "es", name: "Spanish" },
  { code: "fr", name: "French" },
];

function App() {
  const [documents, setDocuments] = useState([]);
  const [selectedDocIndex, setSelectedDocIndex] = useState(null);
  const [selectedPageIndex, setSelectedPageIndex] = useState(0);
  const [selectedText, setSelectedText] = useState("");
  const [searchMatches, setSearchMatches] = useState({});

  // Get currently selected document and page
  const selectedDocument = selectedDocIndex !== null ? documents[selectedDocIndex] : null;
  const selectedPage = selectedDocument?.pages?.[selectedPageIndex] || null;
  const totalPages = selectedDocument?.pages?.length || 0;

  // Get matches for current page
  const currentMatches = searchMatches[`${selectedDocIndex}-${selectedPageIndex}`] || [];

  // Check if there are any documents
  const hasDocuments = documents.length > 0;

  // Handle new documents from FileUpload
  const handleDocumentReady = useCallback((newDocuments) => {
    setDocuments(prev => [...prev, ...newDocuments]);
    if (newDocuments.length > 0) {
      setSelectedDocIndex(documents.length); // Select first new document
      setSelectedPageIndex(0);
    }
  }, [documents.length]);

  // Handle document selection
  const handleSelectDocument = useCallback((docIndex) => {
    setSelectedDocIndex(docIndex);
    setSelectedPageIndex(0);
    setSearchMatches({});
  }, []);

  // Handle page selection
  const handleSelectPage = useCallback((pageIndex) => {
    setSelectedPageIndex(pageIndex);
  }, []);

  // Handle page change (from PageViewer navigation)
  const handlePageChange = useCallback((newPageIndex) => {
    setSelectedPageIndex(newPageIndex);
  }, []);

  // Handle language change for a document
  const handleLanguageChange = useCallback((documentId, docIndex, newLanguage) => {
    setDocuments(prev => prev.map((doc, idx) =>
      idx === docIndex ? { ...doc, language: newLanguage } : doc
    ));
  }, []);

  // Handle document deletion
  const handleDeleteDocument = useCallback((docIndex) => {
    setDocuments(prev => prev.filter((_, idx) => idx !== docIndex));

    // Clear search results
    setSearchMatches({});

    if (selectedDocIndex === docIndex) {
      setSelectedDocIndex(null);
      setSelectedPageIndex(0);
    } else if (selectedDocIndex > docIndex) {
      setSelectedDocIndex(prev => prev - 1);
    }
  }, [selectedDocIndex]);

  // Handle text update from OCR or editing
  const handleUpdateText = useCallback((documentId, pageIdx, newText, ocrCompleted = false) => {
    setDocuments(prev => prev.map(doc => {
      if (doc.document_id === documentId) {
        return {
          ...doc,
          pages: doc.pages.map(page =>
            page.page_idx === pageIdx
              ? { ...page, text: newText, ocrCompleted: ocrCompleted || page.ocrCompleted }
              : page
          )
        };
      }
      return doc;
    }));
  }, []);

  // Handle text download
  const handleDownloadText = useCallback((pageIdx) => {
    if (!selectedDocument) return;
    const page = selectedDocument.pages.find(p => p.page_idx === pageIdx);
    if (!page?.text) return;

    const blob = new Blob([page.text], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${selectedDocument.file_name}_page_${pageIdx}.txt`;
    a.click();
    URL.revokeObjectURL(url);
  }, [selectedDocument]);

  // Handle text selection for translation
  const handleTextSelect = useCallback((e) => {
    const selection = window.getSelection();
    const text = selection?.toString()?.trim();
    if (text) {
      setSelectedText(text);
    }
  }, []);

  // Clear text selection
  const handleClearSelection = useCallback(() => {
    setSelectedText("");
    window.getSelection()?.removeAllRanges();
  }, []);

  // Handle search results
  const handleSearchResults = useCallback((matches) => {
    setSearchMatches(matches);
  }, []);

  // Show large centered upload area if no documents
  if (!hasDocuments) {
    return (
      <div className="app-shell">
        <NavBar />
        <div className="upload-container">
          <div className="upload-wrapper">
            <h1 className="upload-title">Scan Analyzer</h1>
            <p className="upload-subtitle">Upload your documents to get started with OCR and text analysis</p>
            <FileUpload onDocumentReady={handleDocumentReady} isCompact={false} />
          </div>
        </div>
        <Footer />
      </div>
    );
  }

  // Show normal layout with sidebars after documents are uploaded
  return (
    <div className="app-shell">
      <NavBar />
      <div className="main-container">
        {/* Left Sidebar - File Upload & Documents */}
        <aside className="sidebar sidebar-left">
          <FileUpload onDocumentReady={handleDocumentReady} isCompact={true} />
          <DocumentList
            documents={documents}
            selectedIndex={selectedDocIndex}
            onSelect={handleSelectDocument}
            availableLanguages={AVAILABLE_LANGUAGES}
            onLanguageChange={handleLanguageChange}
            onDeleteDocument={handleDeleteDocument}
          />
        </aside>

        {/* Main Content - Page Viewer */}
        <main className="content">
          <PageViewer
            page={selectedPage}
            onUpdateText={handleUpdateText}
            onDownloadText={handleDownloadText}
            onTextSelect={handleTextSelect}
            matches={currentMatches}
            onPageChange={handlePageChange}
            totalPages={totalPages}
            currentIndex={selectedPageIndex}
          />
        </main>

        {/* Right Sidebar - AI, Search, Translate */}
        <aside className="sidebar sidebar-right">
          <AIAssistantSection documents={documents} />
          <SearchSection
            key={documents.length}
            documents={documents}
            selectedDocIndex={selectedDocIndex}
            selectedPageIndex={selectedPageIndex}
            onSelectDocument={handleSelectDocument}
            onSelectPage={handleSelectPage}
            onSearchResults={handleSearchResults}
          />
          <TranslateSection
            selectedText={selectedText}
            onClearSelection={handleClearSelection}
          />
        </aside>
      </div>
      <Footer />
    </div>
  );
}

export default App;