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
  clinicalFlag: {
    padding: '12px 16px',
    background: '#fef3c7',
    borderRadius: '10px',
    fontSize: '14px',
    color: '#92400e',
    lineHeight: '1.5',
  },
};

export default function PatternBrief({ brief }) {
  if (!brief) return null;

  return (
    <div style={s.card}>
      <div style={s.label}>Growth</div>
      <div style={s.heading}>Longitudinal Patterns</div>

      {brief.recurring_concerns?.length > 0 && (
        <div style={s.section}>
          <div style={s.sectionTitle}>Recurring concerns</div>
          <div>
            {brief.recurring_concerns.map((c, i) => (
              <span key={i} style={s.pill}>{c}</span>
            ))}
          </div>
        </div>
      )}

      <div style={s.section}>
        <div style={s.sectionTitle}>Avoidance evolution</div>
        <p style={s.text}>{brief.avoidance_evolution}</p>
      </div>

      <div style={s.section}>
        <div style={s.sectionTitle}>Tone trajectory</div>
        <p style={s.text}>{brief.tone_trajectory}</p>
      </div>

      {brief.clinical_flag && (
        <div style={s.section}>
          <div style={s.sectionTitle}>Clinical flag</div>
          <div style={s.clinicalFlag}>{brief.clinical_flag}</div>
        </div>
      )}
    </div>
  );
}
