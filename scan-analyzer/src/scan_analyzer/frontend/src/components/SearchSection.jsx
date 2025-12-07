import React, { useState } from "react";
import apiClient from "../services/apiClient";

export default function SearchSection({ document, selectedPage, onSelectPage, onSearchResults }) {
  const [searchType, setSearchType] = useState("keyword");
  const [searchQuery, setSearchQuery] = useState("");
  const [searchResults, setSearchResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleSearch = async () => {
    if (!searchQuery.trim()) return;

    setLoading(true);
    setError(null);

    try {
      if (searchType === "keyword") {
        const results = [];
        const allMatches = {};

        for (let pageIndex = 0; pageIndex < document?.pages?.length; pageIndex++) {
          const page = document.pages[pageIndex];
          if (!page.text) continue;

          const matches = await apiClient.exactSearch(searchQuery, page.text, true);

          // Store matches for this page
          if (matches.length > 0) {
            allMatches[pageIndex] = matches;

            results.push({
              pageIndex,
              pageName: page.file.name,
              preview: page.text.substring(0, 100) + '...',
              matchCount: matches.length
            });
          }
        }

        // Update parent component with all matches
        onSearchResults(allMatches);
        setSearchResults(results);
      } else {

        const collectionId = "search_collection";

        try {
          await apiClient.createCollection(collectionId);
        } catch (err) {
        }

        if (document?.document_ids) {
          await apiClient.addDocumentsToCollection(document.document_ids, collectionId);
        }

        const response = await apiClient.queryRAG(searchQuery, collectionId, "search_session");

        setSearchResults([{
          pageIndex: selectedPage,
          pageName: document?.pages?.[selectedPage]?.file.name,
          preview: response.answer
        }]);
      }
    } catch (err) {
      setError(err.message);
      console.error("Search error:", err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="search-section">
      <div className="card">
        <div className="section-title">
          🔍 Search Text
        </div>

        <div className="search-options">
          <button
            className={`option-btn ${searchType === "keyword" ? "active" : ""}`}
            onClick={() => setSearchType("keyword")}
          >
            Keyword
          </button>
          <button
            className={`option-btn ${searchType === "ai" ? "active" : ""}`}
            onClick={() => setSearchType("ai")}
          >
            AI Assistant
          </button>
        </div>

        <input
          type="text"
          className="search-input"
          placeholder={searchType === "keyword" ? "Enter keyword to search..." : "Ask AI to find content..."}
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
          onKeyPress={(e) => e.key === 'Enter' && handleSearch()}
          disabled={loading}
        />

        <button onClick={handleSearch} style={{ width: '100%' }} disabled={loading}>
          {loading ? "Searching..." : "Search"}
        </button>

        {error && (
          <div style={{ marginTop: 10, color: "red", fontSize: 13 }}>
            Error: {error}
          </div>
        )}

        {searchResults.length > 0 && (
          <div style={{ marginTop: '1rem' }}>
            <div style={{ fontSize: '0.9rem', color: 'var(--neon-blue)', marginBottom: '0.5rem' }}>
              Found {searchResults.length} results:
            </div>
            {searchResults.map((result, index) => (
              <div
                key={index}
                onClick={() => onSelectPage(result.pageIndex)}
                style={{
                  padding: '0.5rem',
                  background: selectedPage === result.pageIndex ? 'rgba(0, 243, 255, 0.15)' : 'rgba(0, 243, 255, 0.05)',
                  borderRadius: '6px',
                  marginBottom: '0.5rem',
                  fontSize: '0.8rem',
                  cursor: 'pointer',
                  transition: 'background 0.2s'
                }}
                onMouseEnter={(e) => {
                  if (selectedPage !== result.pageIndex) {
                    e.currentTarget.style.background = 'rgba(0, 243, 255, 0.1)';
                  }
                }}
                onMouseLeave={(e) => {
                  if (selectedPage !== result.pageIndex) {
                    e.currentTarget.style.background = 'rgba(0, 243, 255, 0.05)';
                  }
                }}
              >
                <div style={{ fontWeight: 'bold' }}>{result.pageName}</div>
                {result.matchCount && (
                  <div style={{ color: 'var(--neon-blue)', fontSize: '0.7rem' }}>
                    {result.matchCount} matches
                  </div>
                )}
                <div style={{ color: 'var(--text-secondary)' }}>{result.preview}</div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}