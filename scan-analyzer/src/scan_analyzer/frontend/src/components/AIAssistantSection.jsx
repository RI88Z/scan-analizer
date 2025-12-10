import React, { useState } from "react";
import apiClient from "../services/apiClient";

export default function AIAssistantSection({ documents }) {
  const [query, setQuery] = useState("");
  const [answer, setAnswer] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleAsk = async () => {
    if (!query.trim() || !documents || documents.length === 0) return;

    setLoading(true);
    setError(null);

    try {
      const collectionId = "ai_assistant_collection";

      // Create collection
      try {
        await apiClient.createCollection(collectionId);
      } catch (err) {
        // Collection might already exist
      }

      // Add all documents to collection
      const allDocIds = documents.map(doc => doc.document_id);
      if (allDocIds.length > 0) {
        await apiClient.addDocumentsToCollection(allDocIds, collectionId);
      }

      // Query RAG
      const response = await apiClient.queryRAG(query, collectionId, "ai_assistant_session");
      setAnswer(response.answer);

    } catch (err) {
      setError(err.message);
      console.error("AI Assistant error:", err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="search-section">
      <div className="card">
        <div className="section-title">
          🤖 AI Assistant
        </div>

        <input
          type="text"
          className="search-input"
          placeholder="Ask AI about your documents..."
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          onKeyPress={(e) => e.key === 'Enter' && handleAsk()}
          disabled={loading}
        />

        <button onClick={handleAsk} style={{ width: '100%' }} disabled={loading}>
          {loading ? "Thinking..." : "Ask AI"}
        </button>

        {error && (
          <div style={{ marginTop: 10, color: "red", fontSize: 13 }}>
            Error: {error}
          </div>
        )}

        {answer && (
          <div style={{ marginTop: '1rem' }}>
            <div style={{ fontSize: '0.9rem', color: 'var(--neon-blue)', marginBottom: '0.5rem' }}>
              Answer:
            </div>
            <div className="card" style={{ padding: '0.75rem', backgroundColor: 'rgba(0, 243, 255, 0.05)' }}>
              <div style={{ fontSize: '0.85rem', color: 'var(--text-primary)', whiteSpace: 'pre-wrap' }}>
                {answer}
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
