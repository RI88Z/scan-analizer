import React, { useState, useEffect } from 'react';
import apiClient from '../services/apiClient';

export default function SessionSidebar({ isOpen, onClose, onSessionSelect, currentSessionId }) {
  const [sessions, setSessions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [editingId, setEditingId] = useState(null);
  const [editName, setEditName] = useState('');
  const [deletingId, setDeletingId] = useState(null);

  useEffect(() => {
    if (isOpen) {
      fetchSessions();
    }
  }, [isOpen]);

  const fetchSessions = async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await apiClient.getAllSessions();
      // Handle both direct array response and wrapped response object
      const sessionList = Array.isArray(response) ? response : (response.sessions || []);
      setSessions(sessionList);
    } catch (err) {
      setError(err.message);
      console.error('Failed to fetch sessions:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleNewSession = async () => {
    try {
      const response = await apiClient.createSession();
      const newId = response.id || response.session_id;

      if (apiClient.setCurrentSession) {
        apiClient.setCurrentSession(newId);
      }

      // Notify parent; new session has 0 docs, so upload screen will show naturally
      onSessionSelect(newId);
      fetchSessions();
    } catch (err) {
      setError(err.message);
    }
  };

  const handleSelectSession = (sessionId) => {
    // 1. Update API client state directly
    if (apiClient.setCurrentSession) {
      apiClient.setCurrentSession(sessionId);
    }

    // 2. Notify Parent (App.js)
    // We do NOT fetch documents here. App.js handles fetching when session ID changes.
    // We do NOT call a restore endpoint because it might block or 404.
    onSessionSelect(sessionId);

    // 3. Close sidebar
    onClose();
  };

  const handleStartRename = (session, e) => {
    e.stopPropagation();
    setEditingId(session.id || session.session_id);
    setEditName(session.name || '');
  };

  const handleRename = async (sessionId) => {
    if (!editName.trim()) {
      setEditingId(null);
      return;
    }

    try {
      await apiClient.renameSession(sessionId, editName.trim());
      setEditingId(null);
      fetchSessions();
    } catch (err) {
      setError(err.message);
    }
  };

  const handleDelete = async (sessionId) => {
    if (!window.confirm('Delete this session and all its documents?')) {
      return;
    }

    setDeletingId(sessionId);
    try {
      await apiClient.deleteSession(sessionId);
      if (sessionId === currentSessionId) {
        // Recycle to a new session if current is deleted
        await handleNewSession();
      } else {
        fetchSessions();
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setDeletingId(null);
    }
  };

  const formatDate = (dateString) => {
    if (!dateString) return '';
    const date = new Date(dateString);
    const now = new Date();
    const diff = now - date;
    const days = Math.floor(diff / (1000 * 60 * 60 * 24));

    if (days === 0) {
      return 'Today';
    } else if (days === 1) {
      return 'Yesterday';
    } else if (days < 7) {
      return `${days} days ago`;
    } else {
      return date.toLocaleDateString();
    }
  };

  if (!isOpen) return null;

  return (
    <>
      {/* Overlay */}
      <div
        className="session-overlay"
        onClick={onClose}
        style={{
          position: 'fixed',
          top: 0,
          left: 0,
          right: 0,
          bottom: 0,
          backgroundColor: 'rgba(0, 0, 0, 0.5)',
          zIndex: 999
        }}
      />

      {/* Sidebar */}
      <div
        className="session-sidebar"
        style={{
          position: 'fixed',
          top: 0,
          left: 0,
          width: '320px',
          height: '100vh',
          backgroundColor: 'var(--bg-primary)',
          borderRight: '1px solid var(--border)',
          zIndex: 1000,
          display: 'flex',
          flexDirection: 'column',
          boxShadow: '4px 0 20px rgba(0, 0, 0, 0.3)'
        }}
      >
        {/* Header */}
        <div style={{
          padding: '16px',
          borderBottom: '1px solid var(--border)',
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center'
        }}>
          <h2 style={{ margin: 0, fontSize: '1.1rem' }}>📁 Sessions</h2>
          <button
            onClick={onClose}
            style={{
              background: 'none',
              border: 'none',
              color: 'var(--text-secondary)',
              fontSize: '1.5rem',
              cursor: 'pointer',
              padding: '4px 8px'
            }}
          >
            ×
          </button>
        </div>

        {/* New Session Button */}
        <div style={{ padding: '12px 16px', borderBottom: '1px solid var(--border)' }}>
          <button
            onClick={handleNewSession}
            style={{
              width: '100%',
              padding: '10px 16px',
              backgroundColor: 'var(--accent)',
              color: 'white',
              border: 'none',
              borderRadius: '6px',
              cursor: 'pointer',
              fontSize: '0.9rem',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              gap: '8px'
            }}
          >
            ➕ New Session
          </button>
        </div>

        {/* Sessions List */}
        <div style={{
          flex: 1,
          overflowY: 'auto',
          padding: '8px'
        }}>
          {loading && (
            <div style={{ padding: '20px', textAlign: 'center', color: 'var(--text-secondary)' }}>
              Loading sessions...
            </div>
          )}

          {error && (
            <div style={{
              padding: '12px',
              margin: '8px',
              backgroundColor: 'rgba(255, 0, 0, 0.1)',
              border: '1px solid rgba(255, 0, 0, 0.3)',
              borderRadius: '6px',
              color: '#ff6b6b',
              fontSize: '0.85rem'
            }}>
              {error}
            </div>
          )}

          {!loading && sessions.length === 0 && (
            <div style={{ padding: '20px', textAlign: 'center', color: 'var(--text-secondary)' }}>
              No sessions yet. Create one to get started!
            </div>
          )}

          {sessions.map((session) => {
            const sessId = session.id || session.session_id;
            const isCurrent = sessId === currentSessionId;
            const isEditing = editingId === sessId;

            return (
              <div
                key={sessId}
                style={{
                  padding: '12px',
                  marginBottom: '8px',
                  backgroundColor: isCurrent
                    ? 'rgba(0, 243, 255, 0.1)'
                    : 'var(--bg-secondary)',
                  border: isCurrent
                    ? '1px solid var(--accent)'
                    : '1px solid var(--border)',
                  borderRadius: '8px',
                  cursor: 'pointer',
                  transition: 'all 0.2s',
                  position: 'relative'
                }}
                onClick={() => !isEditing && handleSelectSession(sessId)}
              >
                {/* (Render logic for session item remains the same) */}
                {isEditing ? (
                  <div style={{ display: 'flex', gap: '8px' }}>
                    <input
                      type="text"
                      value={editName}
                      onChange={(e) => setEditName(e.target.value)}
                      onKeyPress={(e) => e.key === 'Enter' && handleRename(sessId)}
                      onClick={(e) => e.stopPropagation()}
                      autoFocus
                      style={{
                        flex: 1,
                        padding: '6px 10px',
                        borderRadius: '4px',
                        border: '1px solid var(--border)',
                        backgroundColor: 'var(--bg-primary)',
                        color: 'var(--text-primary)',
                        fontSize: '0.85rem'
                      }}
                    />
                    <button
                      onClick={(e) => { e.stopPropagation(); handleRename(sessId); }}
                      style={{
                        padding: '6px 12px',
                        backgroundColor: 'var(--accent)',
                        color: 'white',
                        border: 'none',
                        borderRadius: '4px',
                        cursor: 'pointer',
                        fontSize: '0.8rem'
                      }}
                    >
                      Save
                    </button>
                  </div>
                ) : (
                  <>
                    <div style={{
                      display: 'flex',
                      justifyContent: 'space-between',
                      alignItems: 'flex-start',
                      marginBottom: '6px'
                    }}>
                      <div style={{
                        fontWeight: 500,
                        fontSize: '0.9rem',
                        color: 'var(--text-primary)',
                        flex: 1,
                        overflow: 'hidden',
                        textOverflow: 'ellipsis',
                        whiteSpace: 'nowrap',
                        marginRight: '8px'
                      }}>
                        {session.name || `Session ${sessId.slice(0, 8)}...`}
                      </div>
                      <div style={{ display: 'flex', gap: '4px' }}>
                        <button
                          onClick={(e) => handleStartRename(session, e)}
                          title="Rename"
                          style={{
                            background: 'none',
                            border: 'none',
                            color: 'var(--text-secondary)',
                            cursor: 'pointer',
                            padding: '2px 6px',
                            fontSize: '0.8rem'
                          }}
                        >
                          ✏️
                        </button>
                        <button
                          onClick={(e) => { e.stopPropagation(); handleDelete(sessId); }}
                          disabled={deletingId === sessId}
                          title="Delete"
                          style={{
                            background: 'none',
                            border: 'none',
                            color: deletingId === sessId ? '#ccc' : '#ff6b6b',
                            cursor: deletingId === sessId ? 'not-allowed' : 'pointer',
                            padding: '2px 6px',
                            fontSize: '0.8rem'
                          }}
                        >
                          🗑️
                        </button>
                      </div>
                    </div>
                    <div style={{
                      display: 'flex',
                      justifyContent: 'space-between',
                      fontSize: '0.75rem',
                      color: 'var(--text-secondary)'
                    }}>
                      <span>{session.document_count || 0} document{session.document_count !== 1 ? 's' : ''}</span>
                      <span>{formatDate(session.updated_at || session.created_at)}</span>
                    </div>
                  </>
                )}
              </div>
            );
          })}
        </div>
      </div>
    </>
  );
}