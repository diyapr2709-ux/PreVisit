import React from 'react';

const s = {
  card: {
    background: '#fff',
    borderRadius: '16px',
    padding: '28px',
    boxShadow: '0 2px 12px rgba(0,0,0,0.07)',
    marginBottom: '20px',
  },
  label: {
    fontSize: '11px',
    fontWeight: '700',
    letterSpacing: '0.08em',
    textTransform: 'uppercase',
    color: '#10b981',
    marginBottom: '6px',
  },
  heading: { fontSize: '20px', fontWeight: '700', marginBottom: '20px', color: '#1a1a2e' },
  section: { marginBottom: '20px' },
  sectionTitle: {
    fontSize: '12px',
    fontWeight: '700',
    color: '#888',
    textTransform: 'uppercase',
    letterSpacing: '0.06em',
    marginBottom: '8px',
  },
  text: { fontSize: '15px', lineHeight: '1.6', color: '#333' },
  pill: {
    display: 'inline-block',
    background: '#ecfdf5',
    color: '#065f46',
    borderRadius: '20px',
    padding: '4px 12px',
    fontSize: '13px',
    marginRight: '6px',
    marginBottom: '6px',
  },
  marker: {
    padding: '10px 14px',
    background: '#f0fdf4',
    borderRadius: '10px',
    marginBottom: '8px',
    fontSize: '14px',
    color: '#166534',
    lineHeight: '1.5',
  },
  affirmation: {
    padding: '14px 16px',
    background: '#ecfdf5',
    borderRadius: '10px',
    fontSize: '15px',
    color: '#065f46',
    lineHeight: '1.5',
    fontStyle: 'italic',
  },
  empty: { fontSize: '14px', color: '#888', fontStyle: 'italic' },
};

export default function GrowthCard({ card }) {
  if (!card) return null;

  return (
    <div style={s.card}>
      <div style={s.label}>Your Growth</div>
      <div style={s.heading}>How You're Evolving</div>

      {card.streak_themes?.length > 0 && (
        <div style={s.section}>
          <div style={s.sectionTitle}>Recurring themes</div>
          <div>{card.streak_themes.map((t, i) => <span key={i} style={s.pill}>{t}</span>)}</div>
        </div>
      )}

      <div style={s.section}>
        <div style={s.sectionTitle}>Tone over time</div>
        <p style={s.text}>{card.tone_trend}</p>
      </div>

      {card.progress_markers?.length > 0 && (
        <div style={s.section}>
          <div style={s.sectionTitle}>What's changed</div>
          {card.progress_markers.map((m, i) => (
            <div key={i} style={s.marker}>{m}</div>
          ))}
        </div>
      )}

      <div style={s.affirmation}>{card.weekly_affirmation}</div>
    </div>
  );
}
