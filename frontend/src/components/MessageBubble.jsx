import React from 'react';

export default function MessageBubble({ message }) {
  const { role, content, sources } = message;

  if (role === 'user') {
    return (
      <div style={{ 
        textAlign: 'right', 
        color: '#00ff9f', 
        fontFamily: "'JetBrains Mono', monospace", 
        margin: '1rem 0', 
        fontSize: '1rem',
        lineHeight: '1.4',
        whiteSpace: 'pre-wrap',
        wordBreak: 'break-word'
      }}>
        &gt; {content}
      </div>
    );
  }

  return (
    <div style={{ 
      textAlign: 'left', 
      color: '#e0e0e0', 
      fontFamily: "'JetBrains Mono', monospace", 
      margin: '1.5rem 0', 
      fontSize: '0.95rem',
      lineHeight: '1.6',
      wordBreak: 'break-word'
    }}>
      {/* Assistant Response Text */}
      <div style={{ whiteSpace: 'pre-wrap' }}>
        {content}
      </div>

      {/* Citations / Sources Block */}
      {sources && sources.length > 0 && (
        <div style={{ marginTop: '1.5rem' }}>
          <div style={{ 
            color: '#666', 
            fontSize: '0.8rem', 
            fontWeight: 'bold', 
            letterSpacing: '1px', 
            marginBottom: '0.6rem',
            textTransform: 'uppercase'
          }}>
            SOURCES:
          </div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.8rem' }}>
            {sources.map((src, index) => (
              <div key={index} style={{ borderLeft: '1px solid #333', paddingLeft: '0.8rem' }}>
                <span style={{ 
                  color: '#888', 
                  fontSize: '0.8rem', 
                  fontFamily: "'JetBrains Mono', monospace", 
                  display: 'block', 
                  marginBottom: '0.3rem' 
                }}>
                  {src.file}
                </span>
                <pre style={{ 
                  margin: 0, 
                  backgroundColor: '#1a1a1a', 
                  padding: '0.8rem', 
                  overflowX: 'auto', 
                  fontSize: '0.75rem', 
                  color: '#aaa',
                  fontFamily: "'JetBrains Mono', monospace"
                }}>
                  <code>{src.snippet}</code>
                </pre>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
