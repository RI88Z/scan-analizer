import React, { useState } from "react";

export default function SearchSection({ document, selectedPage }) {
  const [searchType, setSearchType] = useState("keyword");
  const [searchQuery, setSearchQuery] = useState("");
  const [searchResults, setSearchResults] = useState([]);

  const handleSearch = () => {
    if (!searchQuery.trim()) return;

    if (searchType === "keyword") {
      const results = [];
      document?.pages?.forEach((page, pageIndex) => {
        if (page.text && page.text.toLowerCase().includes(searchQuery.toLowerCase())) {
          results.push({
            pageIndex,
            pageName: page.file.name,
            preview: page.text.substring(0, 100) + '...'
          });
        }
      });
      setSearchResults(results);
    } else {
      // AI Assistant search placeholder
      setSearchResults([{
        pageIndex: selectedPage,
        pageName: document?.pages?.[selectedPage]?.file.name,
        preview: "AI Assistant: This would connect to an AI service for semantic search"
      }]);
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
        />

        <button onClick={handleSearch} style={{width: '100%'}}>
          Search
        </button>

        {searchResults.length > 0 && (
          <div style={{marginTop: '1rem'}}>
            <div style={{fontSize: '0.9rem', color: 'var(--neon-blue)', marginBottom: '0.5rem'}}>
              Found {searchResults.length} results:
            </div>
            {searchResults.map((result, index) => (
              <div key={index} style={{
                padding: '0.5rem',
                background: 'rgba(0, 243, 255, 0.05)',
                borderRadius: '6px',
                marginBottom: '0.5rem',
                fontSize: '0.8rem'
              }}>
                <div style={{fontWeight: 'bold'}}>{result.pageName}</div>
                <div style={{color: 'var(--text-secondary)'}}>{result.preview}</div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}