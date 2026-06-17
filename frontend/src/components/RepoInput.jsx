import React, { useState } from 'react';
import axios from 'axios';

export default function RepoInput({ onIngested }) {
  const [repoUrl, setRepoUrl] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!repoUrl.trim()) {
      setError('Please enter a repository URL.');
      return;
    }
    
    setLoading(true);
    setError('');
    setSuccess(false);

    try {
      const response = await axios.post('/api/ingest', { repo_url: repoUrl.trim() });
      if (response.status === 200 || response.data.status === 'success') {
        setSuccess(true);
        // Wait 1.5 seconds for the user to read the success text, then proceed
        setTimeout(() => {
          onIngested(repoUrl.trim());
        }, 1500);
      } else {
        setError(response.data.detail || 'Failed to ingest repository.');
      }
    } catch (err) {
      const errMsg = err.response?.data?.detail || err.message || 'An error occurred during ingestion.';
      setError(errMsg);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', width: '100%', maxWidth: '600px', margin: '15vh auto 0 auto' }}>
      <div style={{ textAlign: 'center', marginBottom: '2.5rem' }}>
        <h1 style={{ color: '#00ff9f', fontSize: '2.8rem', fontWeight: 'bold', textTransform: 'uppercase', letterSpacing: '2px', textShadow: '0 0 10px rgba(0, 255, 159, 0.3)', marginBottom: '0.5rem' }}>
          RepoLens
        </h1>
        <p style={{ color: '#888', fontSize: '1rem', fontStyle: 'italic' }}>
          Query any codebase in natural language
        </p>
      </div>

      <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
        <input
          type="text"
          style={{
            width: '100%',
            padding: '1rem',
            backgroundColor: '#1a1a1a',
            border: '1px solid #00ff9f',
            color: '#e0e0e0',
            fontFamily: "'JetBrains Mono', monospace",
            fontSize: '1rem',
            outline: 'none',
          }}
          placeholder="https://github.com/owner/repo"
          value={repoUrl}
          onChange={(e) => setRepoUrl(e.target.value)}
          disabled={loading}
        />
        
        <button
          type="submit"
          className="terminal-btn"
          style={{
            width: '100%',
            background: 'transparent',
            border: '1px solid #00ff9f',
            color: '#00ff9f',
            padding: '1rem',
            fontSize: '1rem',
            fontFamily: "'JetBrains Mono', monospace",
            fontWeight: 'bold',
            cursor: 'pointer',
            transition: 'all 0.2s ease',
          }}
          disabled={loading}
        >
          {loading ? '[ INGESTING... ]' : '[ INGEST REPO ]'}
        </button>
      </form>

      {success && (
        <div style={{ color: '#00ff9f', marginTop: '1.5rem', textAlign: 'center', fontSize: '1rem', fontWeight: '500' }}>
          ✓ Repo ingested. Start asking questions.
        </div>
      )}

      {error && (
        <div className="status-error" style={{ color: '#ff4d4d', marginTop: '1.5rem', padding: '0.8rem', borderLeft: '3px solid #ff4d4d', backgroundColor: 'rgba(255, 77, 77, 0.05)', fontSize: '0.9rem' }}>
          Error: {error}
        </div>
      )}
    </div>
  );
}
