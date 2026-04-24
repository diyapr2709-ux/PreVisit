import React, { useState } from 'react';
import ChatWindow from '../components/chat/ChatWindow';
import PrepCard from '../components/patient/PrepCard';
import GrowthCard from '../components/patient/GrowthCard';

const s = {
  page: {
    minHeight: '100vh',
    background: '#f7f8fc',
    padding: '32px 24px',
    maxWidth: '900px',
    margin: '0 auto',
  },
  header: {
    marginBottom: '28px',
  },
  title: {
    fontSize: '28px',
    fontWeight: '800',
    color: '#1a1a2e',
    marginBottom: '4px',
  },
  subtitle: {
    fontSize: '15px',
    color: '#888',
  },
  layout: {
    display: 'grid',
    gridTemplateColumns: '1fr 1fr',
    gap: '24px',
    alignItems: 'start',
  },
  chatCol: {
    height: '560px',
  },
  resultsCol: {},
  resultsPlaceholder: {
    background: '#fff',
    borderRadius: '16px',
    padding: '40px 28px',
    boxShadow: '0 2px 12px rgba(0,0,0,0.07)',
    textAlign: 'center',
    color: '#aaa',
    fontSize: '15px',
    lineHeight: '1.7',
  },
};

export default function PatientView() {
  const [results, setResults] = useState(null);

  return (
    <div style={s.page}>
      <div style={s.header}>
        <div style={s.title}>PreVisit</div>
        <div style={s.subtitle}>Your session is tomorrow — let's get ready.</div>
      </div>

      <div style={s.layout}>
        <div style={s.chatCol}>
          <ChatWindow onSessionComplete={setResults} />
        </div>

        <div style={s.resultsCol}>
          {results ? (
            <>
              <PrepCard card={results.patient_prep_card} />
              <GrowthCard card={results.patient_growth_card} />
            </>
          ) : (
            <div style={s.resultsPlaceholder}>
              Your prep card and growth summary will appear here once you finish the check-in.
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
