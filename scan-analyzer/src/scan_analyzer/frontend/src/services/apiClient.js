const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';
const defaultLanguage = navigator.languages[0].split('-')[0];

class ScanAnalyzerAPI {
  // ============= DOCUMENT ENDPOINTS =============

  async uploadDocument(file) {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('language', defaultLanguage);

    const response = await fetch(`${API_BASE_URL}/api/documents/upload`, {
      method: 'POST',
      body: formData,
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Upload failed');
    }
    return response.json();
  }

  async getDocumentInfo(documentId) {
    const response = await fetch(`${API_BASE_URL}/api/documents/${documentId}`);

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to fetch document info');
    }
    return response.json();
  }

  async listDocuments() {
    const response = await fetch(`${API_BASE_URL}/api/documents`);

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to list documents');
    }
    return response.json();
  }

  async changeDocumentLanguage(documentId, languageCode) {
    const response = await fetch(`${API_BASE_URL}/api/documents/${documentId}/language/${languageCode}`, {
      method: 'PUT'
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || `Failed to change language for ${languageCode} for document with id ${documentId}`);
    }
    return response.json()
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

  async processOCR(documentId, language = 'eng') {
    const response = await fetch(`${API_BASE_URL}/api/ocr/process`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        document_id: documentId,
        language
      }),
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

    const response = await fetch(url);

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to fetch document text');
    }
    return response.json();
  }

  async updatePageText(documentId, pageIdx, text) {
    const response = await fetch(`${API_BASE_URL}/api/documents/${documentId}/page/${pageIdx}/text`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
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

  async createCollection(collectionId) {
    const formData = new FormData();
    formData.append('collection_id', collectionId);

    const response = await fetch(`${API_BASE_URL}/api/rag/collections/create`, {
      method: 'POST',
      body: formData,
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to create collection');
    }
    return response.json();
  }

  async addDocumentsToCollection(documentIds, collectionId) {
    const response = await fetch(`${API_BASE_URL}/api/rag/collections/add-documents`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        document_ids: documentIds,
        collection_id: collectionId
      }),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to add documents');
    }
    return response.json();
  }

  async listCollections() {
    const response = await fetch(`${API_BASE_URL}/api/rag/collections`);

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to list collections');
    }
    return response.json();
  }

  async deleteCollection(collectionId) {
    const response = await fetch(`${API_BASE_URL}/api/rag/collections/${collectionId}`, {
      method: 'DELETE',
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to delete collection');
    }
    return response.json();
  }

  async queryRAG(query, collectionId, sessionId = 'default') {
    const response = await fetch(`${API_BASE_URL}/api/rag/query`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        query,
        collection_id: collectionId,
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