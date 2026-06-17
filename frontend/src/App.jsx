import React, { useState } from 'react';
import RepoInput from './components/RepoInput';
import ChatWindow from './components/ChatWindow';
import './App.css';

export default function App() {
  const [state, setState] = useState('IDLE'); // 'IDLE' or 'READY'
  const [repoUrl, setRepoUrl] = useState('');

  const handleIngested = (url) => {
    setRepoUrl(url);
    setState('READY');
  };

  const handleReset = () => {
    setRepoUrl('');
    setState('IDLE');
  };

  return (
    <div className="terminal-container">
      {state === 'READY' && (
        <div style={{ 
          display: 'flex', 
          justifyContent: 'space-between', 
          alignItems: 'center', 
          marginBottom: '1rem',
          borderBottom: '1px dashed #333',
          paddingBottom: '0.8rem'
        }}>
          <h2 style={{ color: '#00ff9f', fontSize: '1.2rem', fontWeight: 'bold', letterSpacing: '1px' }}>
            REPOLENS // TERMINAL
          </h2>
          <button 
            onClick={handleReset}
            style={{
              background: 'transparent',
              border: '1px solid #ff4d4d',
              color: '#ff4d4d',
              padding: '0.4rem 0.8rem',
              fontFamily: "'JetBrains Mono', monospace",
              fontSize: '0.75rem',
              cursor: 'pointer',
              fontWeight: 'bold',
              transition: 'all 0.2s'
            }}
            onMouseOver={(e) => {
              e.currentTarget.style.backgroundColor = '#ff4d4d';
              e.currentTarget.style.color = '#0d0d0d';
            }}
            onMouseOut={(e) => {
              e.currentTarget.style.backgroundColor = 'transparent';
              e.currentTarget.style.color = '#ff4d4d';
            }}
          >
            [ RESET SESSION ]
          </button>
        </div>
      )}
      
      {state === 'IDLE' ? (
        <RepoInput onIngested={handleIngested} />
      ) : (
        <ChatWindow repoUrl={repoUrl} />
      )}
    </div>
  );
}
