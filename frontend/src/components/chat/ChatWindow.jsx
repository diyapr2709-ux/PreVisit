import React, { useState, useEffect, useRef } from 'react';
import MessageBubble from './MessageBubble';
import { startSession, sendMessage } from '../../api/client';

const s = {
  container: {
    display: 'flex',
    flexDirection: 'column',
    height: '100%',
    background: '#f7f8fc',
    borderRadius: '16px',
    overflow: 'hidden',
    boxShadow: '0 2px 12px rgba(0,0,0,0.07)',
  },
  header: {
    padding: '20px 24px',
    background: '#fff',
    borderBottom: '1px solid #eee',
    fontSize: '15px',
    fontWeight: '600',
    color: '#1a1a2e',
  },
  messages: {
    flex: 1,
    overflowY: 'auto',
    padding: '20px 24px',
  },
  inputRow: {
    display: 'flex',
    gap: '10px',
    padding: '16px 24px',
    background: '#fff',
    borderTop: '1px solid #eee',
  },
  input: {
    flex: 1,
    padding: '12px 16px',
    borderRadius: '12px',
    border: '1px solid #ddd',
    fontSize: '15px',
    outline: 'none',
    resize: 'none',
  },
  button: {
    padding: '12px 20px',
    borderRadius: '12px',
    background: '#5b6af0',
    color: '#fff',
    border: 'none',
    fontWeight: '600',
    fontSize: '15px',
    cursor: 'pointer',
  },
  buttonDisabled: {
    opacity: 0.5,
    cursor: 'not-allowed',
  },
  typing: {
    padding: '8px 16px',
    fontSize: '13px',
    color: '#888',
    fontStyle: 'italic',
  },
};

export default function ChatWindow({ onSessionComplete }) {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [done, setDone] = useState(false);
  const bottomRef = useRef(null);

  useEffect(() => {
    (async () => {
      const data = await startSession();
      setMessages([{ role: 'intake', content: data.reply }]);
    })();
  }, []);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, loading]);

  const handleSend = async () => {
    if (!input.trim() || loading || done) return;
    const text = input.trim();
    setInput('');
    setMessages(prev => [...prev, { role: 'patient', content: text }]);
    setLoading(true);

    try {
      const data = await sendMessage(text);
      setMessages(prev => [...prev, { role: 'intake', content: data.reply }]);

      if (data.done) {
        setDone(true);
        onSessionComplete({
          patient_prep_card: data.patient_prep_card,
          patient_growth_card: data.patient_growth_card,
        });
      }
    } catch (err) {
      setMessages(prev => [...prev, { role: 'intake', content: 'Something went wrong. Please try again.' }]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div style={s.container}>
      <div style={s.header}>PreVisit Check-In</div>
      <div style={s.messages}>
        {messages.map((m, i) => (
          <MessageBubble key={i} role={m.role} content={m.content} />
        ))}
        {loading && <div style={s.typing}>Listening...</div>}
        <div ref={bottomRef} />
      </div>
      {!done && (
        <div style={s.inputRow}>
          <textarea
            style={s.input}
            rows={2}
            value={input}
            onChange={e => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="What's been on your mind this week?"
            disabled={loading}
          />
          <button
            style={{ ...s.button, ...(loading ? s.buttonDisabled : {}) }}
            onClick={handleSend}
            disabled={loading}
          >
            Send
          </button>
        </div>
      )}
    </div>
  );
}
