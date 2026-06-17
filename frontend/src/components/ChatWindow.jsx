import React, { useState, useEffect, useRef } from 'react';
import axios from 'axios';
import MessageBubble from './MessageBubble';

export default function ChatWindow({ repoUrl }) {
  const [messages, setMessages] = useState([
    {
      role: 'assistant',
      content: `RepoLens initialized. Codebase: ${repoUrl}\nAsk any question about the codebase (e.g. "What does main.py do?" or "Show me where the API routes are defined").`
    }
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef(null);

  // Auto scroll to bottom whenever messages change
  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!input.trim() || loading) return;

    const question = input.trim();
    setInput('');
    setLoading(true);

    // 1. Append User Question
    setMessages((prev) => [...prev, { role: 'user', content: question }]);

    // 2. Append temporary [ thinking... ] message
    setMessages((prev) => [
      ...prev,
      { role: 'assistant', content: '[ thinking... ]', isThinking: true }
    ]);

    try {
      const response = await axios.post('/api/query', {
        repo_url: repoUrl,
        question: question
      });

      // 3. Replace the thinking message with actual response
      setMessages((prev) => {
        const cleaned = prev.filter((msg) => !msg.isThinking);
        return [
          ...cleaned,
          {
            role: 'assistant',
            content: response.data.answer,
            sources: response.data.sources
          }
        ];
      });
    } catch (err) {
      const errMsg = err.response?.data?.detail || err.message || 'An error occurred.';
      setMessages((prev) => {
        const cleaned = prev.filter((msg) => !msg.isThinking);
        return [
          ...cleaned,
          {
            role: 'assistant',
            content: `Error occurred: ${errMsg}`
          }
        ];
      });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: '85vh', width: '100%' }}>
      {/* Target Repo Banner */}
      <div style={{ 
        padding: '0.8rem 1rem', 
        borderBottom: '1px solid #333', 
        color: '#888', 
        fontSize: '0.8rem', 
        display: 'flex', 
        justifyContent: 'space-between',
        alignItems: 'center',
        backgroundColor: '#0a0a0a'
      }}>
        <span>TARGET_REPO: {repoUrl}</span>
        <span style={{ color: '#00ff9f', fontSize: '0.75rem', animation: 'pulse 2s infinite' }}>● ONLINE</span>
      </div>

      {/* Message History Area */}
      <div style={{ 
        flexGrow: 1, 
        padding: '1.5rem', 
        overflowY: 'auto', 
        display: 'flex', 
        flexDirection: 'column', 
        gap: '1rem',
        backgroundColor: '#080808'
      }}>
        {messages.map((msg, index) => (
          <MessageBubble key={index} message={msg} />
        ))}
        <div ref={messagesEndRef} />
      </div>

      {/* Input Form Bar */}
      <form onSubmit={handleSubmit} style={{ 
        display: 'flex', 
        border: '1px solid #00ff9f', 
        backgroundColor: '#111' 
      }}>
        <input
          type="text"
          style={{
            flexGrow: 1,
            background: 'transparent',
            border: 'none',
            padding: '1rem',
            color: '#e0e0e0',
            fontFamily: "'JetBrains Mono', monospace",
            fontSize: '0.95rem',
            outline: 'none'
          }}
          placeholder="Ask anything about this codebase..."
          value={input}
          onChange={(e) => setInput(e.target.value)}
          disabled={loading}
        />
        <button
          type="submit"
          style={{
            background: 'transparent',
            border: 'none',
            borderLeft: '1px solid #00ff9f',
            padding: '0 2rem',
            color: '#00ff9f',
            fontFamily: "'JetBrains Mono', monospace",
            fontWeight: 'bold',
            fontSize: '0.95rem',
            cursor: 'pointer',
            transition: 'all 0.2s ease',
          }}
          disabled={loading || !input.trim()}
          onMouseOver={(e) => {
            if (!loading && input.trim()) {
              e.currentTarget.style.backgroundColor = '#00ff9f';
              e.currentTarget.style.color = '#0d0d0d';
            }
          }}
          onMouseOut={(e) => {
            e.currentTarget.style.backgroundColor = 'transparent';
            e.currentTarget.style.color = '#00ff9f';
          }}
        >
          [ ASK ]
        </button>
      </form>
    </div>
  );
}
