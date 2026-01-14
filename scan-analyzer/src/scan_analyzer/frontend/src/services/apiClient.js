const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';
const defaultLanguage = navigator.languages[0].split('-')[0];

// Session management
const SESSION_KEY = 'scan_analyzer_session_id';

function getOrCreateSessionId() {
  // FIX: Use localStorage consistently (was using sessionStorage)
  let sessionId = localStorage.getItem(SESSION_KEY);
  if (!sessionId) {
    const timestamp = Date.now();
    const random1 = Math.random().toString(36).substring(2, 15);
    const random2 = Math.random().toString(36).substring(2, 15);
    sessionId = `session_${timestamp}_${random1}${random2}`;
    localStorage.setItem(SESSION_KEY, sessionId);
  }
  return sessionId;
}

function setSessionId(sessionId) {
  localStorage.setItem(SESSION_KEY, sessionId);
}

function getSessionHeaders() {
  return {
    'x-session-id': getOrCreateSessionId()
  };
}

class ScanAnalyzerAPI {
  // ============= SESSION MANAGEMENT =============

  getSessionId() {
    return getOrCreateSessionId();
  }

  setCurrentSession(sessionId) {
    setSessionId(sessionId);
  }

  clearSession() {
    localStorage.removeItem(SESSION_KEY);
  }

  async getAllSessions() {
    const response = await fetch(`${API_BASE_URL}/api/sessions`, {
      headers: getSessionHeaders()
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to fetch sessions');
    }
    return response.json();
  }

  async createSession(name = null) {
    const formData = new FormData();
    formData.append('name', name || 'New Session');

    const response = await fetch(`${API_BASE_URL}/api/sessions`, {
      method: 'POST',
      headers: getSessionHeaders(),
      body: formData
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to create session');
    }
    return response.json();
  }

  async getSession(sessionId) {
    const response = await fetch(`${API_BASE_URL}/api/sessions/${sessionId}`, {
      headers: getSessionHeaders()
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to fetch session');
    }
    return response.json();
  }

  async renameSession(sessionId, newName) {
    const response = await fetch(`${API_BASE_URL}/api/sessions/${sessionId}/rename`, {
      method: 'PUT',
      headers: {
        'Content-Type': 'application/json',
        ...getSessionHeaders()
      },
      body: JSON.stringify({ name: newName })
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to rename session');
    }
    return response.json();
  }

  async deleteSession(sessionId) {
    const response = await fetch(`${API_BASE_URL}/api/sessions/${sessionId}`, {
      method: 'DELETE',
      headers: getSessionHeaders()
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to delete session');
    }
    return response.json();
  }

  // Get documents with full page details for a session
  async getSessionDocuments(sessionId) {
    // First set the session
    this.setCurrentSession(sessionId);

    const response = await fetch(`${API_BASE_URL}/api/sessions/${sessionId}/documents`, {
      headers: getSessionHeaders()
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to fetch session documents');
    }
    return response.json();
  }

  // ============= DOCUMENT ENDPOINTS =============

  async uploadDocument(file) {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('language', defaultLanguage);

    const response = await fetch(`${API_BASE_URL}/api/documents/upload`, {
      method: 'POST',
      headers: getSessionHeaders(),
      body: formData,
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Upload failed');
    }
    return response.json();
  }

  async deleteDocument(documentId) {
    const response = await fetch(`${API_BASE_URL}/api/documents/${documentId}`, {
      method: 'DELETE',
      headers: getSessionHeaders()
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to delete document');
    }
    return response.json();
  }

  async getDocumentInfo(documentId) {
    const response = await fetch(`${API_BASE_URL}/api/documents/${documentId}`, {
      headers: getSessionHeaders()
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to fetch document info');
    }
    return response.json();
  }

  async listDocuments() {
    const response = await fetch(`${API_BASE_URL}/api/documents`, {
      headers: getSessionHeaders()
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to list documents');
    }
    return response.json();
  }

  async changeDocumentLanguage(documentId, languageCode) {
    const response = await fetch(`${API_BASE_URL}/api/documents/${documentId}/language/${languageCode}`, {
      method: 'POST',
      headers: getSessionHeaders()
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || `Failed to change language`);
    }
    return response.json();
  }

  // ============= OCR ENDPOINTS =============

  async getAvailableLanguages() {
    const response = await fetch(`${API_BASE_URL}/api/documents/languages`);

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to fetch languages');
    }
    return response.json();
  }

  async processOCR(documentId) {
    const response = await fetch(`${API_BASE_URL}/api/documents/${documentId}/ocr`, {
      method: 'POST',
      headers: getSessionHeaders()
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'OCR processing failed');
    }
    return response.json();
  }

  async getDocumentText(documentId, pageIdx = null) {
    const url = pageIdx !== null
      ? `${API_BASE_URL}/api/documents/${documentId}/text?page_idx=${pageIdx}`
      : `${API_BASE_URL}/api/documents/${documentId}/text`;

    const response = await fetch(url, {
      headers: getSessionHeaders()
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to fetch document text');
    }
    return response.json();
  }

  async updatePageText(documentId, pageIdx, text) {
    const response = await fetch(`${API_BASE_URL}/api/documents/${documentId}/page/${pageIdx}/text`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        ...getSessionHeaders()
      },
      body: JSON.stringify({ text }),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to update page text');
    }
    return response.json();
  }

  // ============= SEARCH ENDPOINTS =============

  async exactSearch(query, text, caseSensitive = true) {
    const response = await fetch(`${API_BASE_URL}/api/search/exact`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        query,
        text,
        case_sensitive: caseSensitive
      }),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Search failed');
    }
    return response.json();
  }

  async semanticSearch(query, text, language = 'eng', windowBufferSize = 0, threshold = 0.7) {
    const response = await fetch(`${API_BASE_URL}/api/search/semantic`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        query,
        text,
        language,
        window_buffer_size: windowBufferSize,
        threshold
      }),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Semantic search failed');
    }
    return response.json();
  }

  // ============= RAG ENDPOINTS =============

  async queryRAG(query, sessionId = 'default') {
    const response = await fetch(`${API_BASE_URL}/api/rag/query`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        ...getSessionHeaders()
      },
      body: JSON.stringify({
        query,
        session_id: sessionId
      }),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'RAG query failed');
    }
    return response.json();
  }

  async getConversationHistory(sessionId) {
    const response = await fetch(`${API_BASE_URL}/api/rag/conversation/${sessionId}`);

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to get conversation');
    }
    return response.json();
  }

  async clearConversation(sessionId) {
    const response = await fetch(`${API_BASE_URL}/api/rag/conversation/${sessionId}`, {
      method: 'DELETE',
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to clear conversation');
    }
    return response.json();
  }

  // ============= TRANSLATOR ENDPOINTS =============

  async translateText(text, targetLanguage, provider = 'google') {
    const response = await fetch(`${API_BASE_URL}/api/tools/translate-text`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        text: text,
        target_language: targetLanguage,
        provider: provider
      }),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Translation failed');
    }
    return response.json();
  }
}

export default new ScanAnalyzerAPI();