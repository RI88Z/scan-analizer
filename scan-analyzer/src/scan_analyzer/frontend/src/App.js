import React, { useState, useCallback, useEffect } from 'react';
import './App.css';
import NavBar from './components/NavBar';
import Footer from './components/Footer';
import FileUpload from './components/FileUpload';
import DocumentList from './components/DocumentList';
import PageViewer from './components/PageViewer';
import SearchSection from './components/SearchSection';
import TranslateSection from './components/TranslateSection';
import AIAssistantSection from './components/AIAssistantSection';
import SessionSection from './components/SessionSection';
import apiClient from './services/apiClient';

const AVAILABLE_LANGUAGES = [
  { code: "en", name: "English" },
  { code: "pl", name: "Polish" },
  { code: "de", name: "German" },
  { code: "es", name: "Spanish" },
  { code: "fr", name: "French" },
];

function App() {
  // Session state
  const [sessionId, setSessionId] = useState("");
  const [isSessionSidebarOpen, setIsSessionSidebarOpen] = useState(false);

  // Document state
  const [documents, setDocuments] = useState([]);
  const [selectedDocIndex, setSelectedDocIndex] = useState(null);
  const [selectedPageIndex, setSelectedPageIndex] = useState(0);
  const [selectedText, setSelectedText] = useState("");
  const [searchMatches, setSearchMatches] = useState({});
  const [isLoading, setIsLoading] = useState(true);

  // Initialize session on mount
  useEffect(() => {
    const initSession = async () => {
      setIsLoading(true);
      try {
        const currentSessionId = apiClient.getSessionId();
        setSessionId(currentSessionId);

        // Try to load documents for this session
        await loadSessionDocuments(currentSessionId);
      } catch (err) {
        console.error("Failed to init session:", err);
      } finally {
        setIsLoading(false);
      }
    };

    initSession();
  }, []);

  // Load documents for a session (with full page data)
  const loadSessionDocuments = async (sessId) => {
    try {
      // Use the session documents endpoint that returns pages
      const response = await apiClient.getSessionDocuments(sessId);
      const docs = response.documents || [];

      // Transform to frontend format with all required fields
      const formattedDocs = docs.map(doc => {
        // Determine file type from file_name extension
        const fileName = doc.file_name || "document";
        const ext = fileName.toLowerCase().split('.').pop();
        let fileType = "application/octet-stream";
        if (ext === "pdf") fileType = "application/pdf";
        else if (["jpg", "jpeg"].includes(ext)) fileType = "image/jpeg";
        else if (ext === "png") fileType = "image/png";
        else if (ext === "gif") fileType = "image/gif";
        else if (ext === "webp") fileType = "image/webp";
        else if (ext === "tiff" || ext === "tif") fileType = "image/tiff";

        return {
          document_id: doc.document_id,
          file_name: fileName,
          language: doc.language,
          page_count: doc.page_count || (doc.pages ? doc.pages.length : 0),
          ocr_read: doc.ocr_completed,
          pages: (doc.pages || []).map((p, idx) => ({
            page_idx: p.page_idx !== undefined ? p.page_idx : idx,
            text: p.text || "",
            ocrCompleted: p.ocr_completed || false,
            document_id: doc.document_id,
            file_name: fileName,
            type: fileType,
            // No url or file for restored documents - PageViewer handles this
          }))
        };
      });

      setDocuments(formattedDocs);
      setSelectedDocIndex(formattedDocs.length > 0 ? 0 : null);
      setSelectedPageIndex(0);
      setSearchMatches({});
    } catch (err) {
      console.error("Failed to load session documents:", err);
      setDocuments([]);
      setSelectedDocIndex(null);
    }
  };


  // Handle session selection from sidebar
  const handleSessionSelect = useCallback(async (newSessionId) => {
    setIsLoading(true);
    setIsSessionSidebarOpen(false);

    // Update session
    apiClient.setCurrentSession(newSessionId);
    setSessionId(newSessionId);

    // Load documents for the new session
    await loadSessionDocuments(newSessionId);
    setIsLoading(false);
  }, []);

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
      setSelectedDocIndex(documents.length);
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
    const docToDelete = documents[docIndex];
    if (docToDelete) {
      apiClient.deleteDocument(docToDelete.document_id).catch(console.error);
    }

    setDocuments(prev => prev.filter((_, idx) => idx !== docIndex));
    setSearchMatches({});

    if (selectedDocIndex === docIndex) {
      setSelectedDocIndex(null);
      setSelectedPageIndex(0);
    } else if (selectedDocIndex > docIndex) {
      setSelectedDocIndex(prev => prev - 1);
    }
  }, [selectedDocIndex, documents]);

  // Handle text update from OCR or editing
  const handleUpdateText = useCallback((documentId, pageIdx, newText, ocrCompleted = false) => {
    setDocuments(prev => prev.map(doc => {
      if (doc.document_id === documentId) {
        return {
          ...doc,
          ocr_read: ocrCompleted ? true : doc.ocr_read,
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

  // Loading state
  if (isLoading) {
    return (
      <div className="app-shell">
        <NavBar
          onOpenSessions={() => setIsSessionSidebarOpen(true)}
          currentSessionId={sessionId}
        />
        <div className="upload-container">
          <div className="upload-wrapper">
            <h1 className="upload-title">Loading...</h1>
            <p className="upload-subtitle">Restoring your session</p>
          </div>
        </div>
        <Footer />
      </div>
    );
  }

  // Show large centered upload area if no documents
  if (!hasDocuments) {
    return (
      <div className="app-shell">
        <NavBar
          onOpenSessions={() => setIsSessionSidebarOpen(true)}
          currentSessionId={sessionId}
        />
        <SessionSection
          isOpen={isSessionSidebarOpen}
          onClose={() => setIsSessionSidebarOpen(false)}
          onSessionSelect={handleSessionSelect}
          currentSessionId={sessionId}
        />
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
      <NavBar
        onOpenSessions={() => setIsSessionSidebarOpen(true)}
        currentSessionId={sessionId}
      />
      <SessionSection
        isOpen={isSessionSidebarOpen}
        onClose={() => setIsSessionSidebarOpen(false)}
        onSessionSelect={handleSessionSelect}
        currentSessionId={sessionId}
      />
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
            onUpdateText={handleUpdateText}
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
          <AIAssistantSection documents={documents} sessionId={sessionId} />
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