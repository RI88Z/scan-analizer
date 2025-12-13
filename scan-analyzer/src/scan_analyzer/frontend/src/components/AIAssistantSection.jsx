import { useState } from "react";
import apiClient from "../services/apiClient";

export default function AIAssistantSection({ documents }) {
  const [query, setQuery] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [conversationHistory, setConversationHistory] = useState([]);

  const handleAsk = async () => {
    if (!query.trim()) return;

    if (documents.length === 0) {
      setError("Please upload documents first");
      return;
    }

    setLoading(true);
    setError(null);

    try {
      // Query RAG - documents are automatically in session collection
      const response = await apiClient.queryRAG(query, "ai_assistant");

      // Add to conversation history
      setConversationHistory(prev => [
        ...prev,
        { role: "user", text: query },
        { role: "assistant", text: response.answer }
      ]);

      setQuery(""); // Clear input after successful query

    } catch (err) {
      setError(err.message);
      console.error("AI Assistant error:", err);
    } finally {
      setLoading(false);
    }
  };

  const handleClearConversation = async () => {
    try {
      await apiClient.clearConversation("ai_assistant");
      setConversationHistory([]);
      setError(null);
    } catch (err) {
      setError(`Failed to clear conversation: ${err.message}`);
    }
  };

  return (
    <div className="search-section">
      <div className="card">
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <div className="section-title">
            🤖 AI Assistant
          </div>
          {conversationHistory.length > 0 && (
            <button
              onClick={handleClearConversation}
              style={{
                padding: '0.4rem 0.8rem',
                fontSize: '0.75rem',
                backgroundColor: 'rgba(255, 255, 255, 0.1)',
                border: '1px solid rgba(255, 255, 255, 0.2)'
              }}
            >
              Clear Chat
            </button>
          )}
        </div>

        {conversationHistory.length > 0 && (
          <div style={{ marginTop: '1rem', maxHeight: '300px', overflowY: 'auto' }}>
            {conversationHistory.map((msg, idx) => (
              <div
                key={idx}
                style={{
                  marginBottom: '0.75rem',
                  padding: '0.75rem',
                  backgroundColor: msg.role === 'user'
                    ? 'rgba(0, 243, 255, 0.05)'
                    : 'rgba(255, 255, 255, 0.03)',
                  borderLeft: `3px solid ${msg.role === 'user' ? 'var(--neon-blue)' : 'var(--neon-pink)'}`,
                  borderRadius: '4px'
                }}
              >
                <div style={{
                  fontSize: '0.75rem',
                  color: msg.role === 'user' ? 'var(--neon-blue)' : 'var(--neon-pink)',
                  marginBottom: '0.25rem',
                  fontWeight: 600
                }}>
                  {msg.role === 'user' ? 'You' : 'AI'}
                </div>
                <div style={{ fontSize: '0.85rem', whiteSpace: 'pre-wrap' }}>
                  {msg.text}
                </div>
              </div>
            ))}
          </div>
        )}

        <div style={{ marginTop: '1rem' }}>
          <input
            type="text"
            className="search-input"
            placeholder="Ask AI about your documents..."
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && handleAsk()}
            disabled={loading}
          />

          <button onClick={handleAsk} style={{ width: '100%', marginTop: '0.5rem' }} disabled={loading || !query.trim()}>
            {loading ? "Thinking..." : "Ask AI"}
          </button>
        </div>

        {error && (
          <div style={{ marginTop: 10, color: "red", fontSize: 13 }}>
            Error: {error}
          </div>
        )}
      </div>
    </div>
  );
}
