import React, { useState, useEffect } from 'react';
import TherapistBrief from './TherapistBrief';
import PatternBrief from './PatternBrief';
import { getTherapistBrief } from '../../api/client';

const s = {
  container: { padding: '0' },
  error: {
    padding: '20px',
    background: '#fef2f2',
    borderRadius: '12px',
    color: '#991b1b',
    fontSize: '14px',
  },
  empty: {
    padding: '40px',
    textAlign: 'center',
    color: '#888',
    fontSize: '15px',
  },
  refreshBtn: {
    marginTop: '16px',
    padding: '10px 20px',
    background: '#5b6af0',
    color: '#fff',
    border: 'none',
    borderRadius: '10px',
    cursor: 'pointer',
    fontSize: '14px',
  },
};

export default function Dashboard() {
  const [data, setData] = useState(null);
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(true);

  const load = async () => {
    setLoading(true);
    setError(null);
    try {
      const result = await getTherapistBrief();
      setData(result);
    } catch (e) {
      setError('No session data available yet. Complete a patient session first.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { load(); }, []);

  if (loading) return <div style={s.empty}>Loading...</div>;

  if (error) {
    return (
      <div style={s.error}>
        {error}
        <br />
        <button style={s.refreshBtn} onClick={load}>Refresh</button>
      </div>
    );
  }

  return (
    <div style={s.container}>
      <TherapistBrief brief={data?.therapist_brief} />
      <PatternBrief brief={data?.therapist_pattern_brief} />
    </div>
  );
}
