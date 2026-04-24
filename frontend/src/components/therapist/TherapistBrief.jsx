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
    color: '#5b6af0',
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
  flag: {
    display: 'inline-block',
    background: '#fef3c7',
    color: '#92400e',
    borderRadius: '20px',
    padding: '4px 12px',
    fontSize: '13px',
    marginRight: '6px',
    marginBottom: '6px',
  },
  urgentBanner: {
    padding: '12px 16px',
    background: '#fef2f2',
    borderRadius: '10px',
    color: '#991b1b',
    fontWeight: '700',
    marginBottom: '20px',
  },
  focusBox: {
    padding: '14px 16px',
    background: '#f0f1ff',
    borderRadius: '10px',
    fontSize: '15px',
    color: '#1a1a2e',
    lineHeight: '1.5',
  },
};

export default function TherapistBrief({ brief }) {
  if (!brief) return null;

  return (
    <div style={s.card}>
      <div style={s.label}>Analyst</div>
      <div style={s.heading}>Session Brief</div>

      {brief.urgency && (
        <div style={s.urgentBanner}>URGENT — Review crisis signal before session</div>
      )}

      <div style={s.section}>
        <div style={s.sectionTitle}>Session context</div>
        <p style={s.text}>{brief.session_context}</p>
      </div>

      <div style={s.section}>
        <div style={s.sectionTitle}>Analyst read</div>
        <p style={s.text}>{brief.analyst_read}</p>
      </div>

      {brief.avoidance_flags?.length > 0 && (
        <div style={s.section}>
          <div style={s.sectionTitle}>Avoidance flags</div>
          <div>
            {brief.avoidance_flags.map((f, i) => (
              <span key={i} style={s.flag}>{f}</span>
            ))}
          </div>
        </div>
      )}

      <div style={s.section}>
        <div style={s.sectionTitle}>Suggested focus</div>
        <div style={s.focusBox}>{brief.suggested_focus}</div>
      </div>

      {brief.growth_delta && (
        <div style={s.section}>
          <div style={s.sectionTitle}>Growth delta</div>
          <p style={s.text}>{brief.growth_delta.tone_trend}</p>
        </div>
      )}
    </div>
  );
}
