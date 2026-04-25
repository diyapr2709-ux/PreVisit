import React from 'react';
import { BrowserRouter, Routes, Route, Link } from 'react-router-dom';
import PatientView from './pages/PatientView';
import TherapistView from './pages/TherapistView';

const navStyle = {
  display: 'flex',
  gap: '24px',
  padding: '16px 24px',
  background: '#fff',
  borderBottom: '1px solid #eee',
  position: 'sticky',
  top: 0,
  zIndex: 10,
};

const linkStyle = {
  textDecoration: 'none',
  fontWeight: '600',
  fontSize: '14px',
  color: '#5b6af0',
};

export default function App() {
  return (
    <BrowserRouter>
      <nav style={navStyle}>
        <Link to="/" style={linkStyle}>Patient</Link>
        <Link to="/therapist" style={linkStyle}>Therapist</Link>
      </nav>
      <Routes>
        <Route path="/" element={<PatientView />} />
        <Route path="/therapist" element={<TherapistView />} />
      </Routes>
    </BrowserRouter>
  );
}
