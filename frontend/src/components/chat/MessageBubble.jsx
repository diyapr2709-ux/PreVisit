import React from 'react';

const styles = {
  wrapper: (isPatient) => ({
    display: 'flex',
    justifyContent: isPatient ? 'flex-end' : 'flex-start',
    marginBottom: '12px',
  }),
  bubble: (isPatient) => ({
    maxWidth: '72%',
    padding: '12px 16px',
    borderRadius: isPatient ? '18px 18px 4px 18px' : '18px 18px 18px 4px',
    background: isPatient ? '#5b6af0' : '#ffffff',
    color: isPatient ? '#fff' : '#1a1a2e',
    fontSize: '15px',
    lineHeight: '1.5',
    boxShadow: '0 1px 3px rgba(0,0,0,0.08)',
  }),
};

export default function MessageBubble({ role, content }) {
  const isPatient = role === 'patient';
  return (
    <div style={styles.wrapper(isPatient)}>
      <div style={styles.bubble(isPatient)}>{content}</div>
    </div>
  );
}
