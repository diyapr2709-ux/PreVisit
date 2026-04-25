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
  heading: {
    fontSize: '20px',
    fontWeight: '700',
    marginBottom: '20px',
    color: '#1a1a2e',
  },
  section: { marginBottom: '20px' },
  sectionTitle: {
    fontSize: '12px',
    fontWeight: '700',
    color: '#888',
    textTransform: 'uppercase',
    letterSpacing: '0.06em',
    marginBottom: '6px',
  },
  text: { fontSize: '15px', lineHeight: '1.6', color: '#333' },
  questionList: { listStyle: 'none', padding: 0 },
  questionItem: {
    padding: '10px 14px',
    background: '#f0f1ff',
    borderRadius: '10px',
    marginBottom: '8px',
    fontSize: '15px',
    color: '#1a1a2e',
    lineHeight: '1.5',
  },
  affirmation: {
    padding: '14px 16px',
    background: '#f0fdf4',
    borderRadius: '10px',
    fontSize: '15px',
    color: '#166534',
    lineHeight: '1.5',
    fontStyle: 'italic',
  },
  crisis: {
    padding: '14px 16px',
    background: '#fef2f2',
    borderRadius: '10px',
    fontSize: '14px',
    color: '#991b1b',
    lineHeight: '1.6',
    marginBottom: '16px',
  },
};

export default function PrepCard({ card }) {
  if (!card) return null;

  if (card.urgency) {
    return (
      <div style={s.card}>
        <div style={s.label}>PreVisit</div>
        <div style={s.heading}>Before Your Session</div>
        <div style={s.crisis}>
          <strong>Important:</strong> {card.crisis_resource}
        </div>
        <div style={s.section}>
          <div style={s.sectionTitle}>What to bring tomorrow</div>
          <ul style={s.questionList}>
            {card.questions_to_bring?.map((q, i) => (
              <li key={i} style={s.questionItem}>{q}</li>
            ))}
          </ul>
        </div>
      </div>
    );
  }

  return (
    <div style={s.card}>
      <div style={s.label}>PreVisit</div>
      <div style={s.heading}>Before Your Session</div>

      <div style={s.section}>
        <div style={s.sectionTitle}>What came up</div>
        <p style={s.text}>{card.what_came_up}</p>
      </div>

      <div style={s.section}>
        <div style={s.sectionTitle}>What might really be going on</div>
        <p style={s.text}>{card.real_vs_surface}</p>
      </div>

      <div style={s.section}>
        <div style={s.sectionTitle}>3 questions to bring tomorrow</div>
        <ul style={s.questionList}>
          {card.questions_to_bring?.map((q, i) => (
            <li key={i} style={s.questionItem}>{q}</li>
          ))}
        </ul>
      </div>

      <div style={s.affirmation}>{card.affirmation}</div>
    </div>
  );
}
