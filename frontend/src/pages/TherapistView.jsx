import React from 'react';
import Dashboard from '../components/therapist/Dashboard';

const s = {
  page: {
    minHeight: '100vh',
    background: '#f7f8fc',
    padding: '32px 24px',
    maxWidth: '760px',
    margin: '0 auto',
  },
  header: { marginBottom: '28px' },
  title: { fontSize: '28px', fontWeight: '800', color: '#1a1a2e', marginBottom: '4px' },
  subtitle: { fontSize: '15px', color: '#888' },
};

export default function TherapistView() {
  return (
    <div style={s.page}>
      <div style={s.header}>
        <div style={s.title}>Therapist Dashboard</div>
        <div style={s.subtitle}>Patient intake summary — demo_patient_001</div>
      </div>
      <Dashboard />
    </div>
  );
}
