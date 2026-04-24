const BASE = '';  // proxied to http://localhost:8000 via package.json proxy

export const PATIENT_ID = 'demo_patient_001';

export async function startSession() {
  const res = await fetch(`${BASE}/session/start?patient_id=${PATIENT_ID}`);
  return res.json();
}

export async function sendMessage(message) {
  const res = await fetch(`${BASE}/session/chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ patient_id: PATIENT_ID, message }),
  });
  if (!res.ok) {
    const text = await res.text();
    throw new Error(text);
  }
  return res.json();
}

export async function getTherapistBrief() {
  const res = await fetch(`${BASE}/therapist/brief?patient_id=${PATIENT_ID}`);
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export async function deleteData() {
  const res = await fetch(`${BASE}/session/data`, {
    method: 'DELETE',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ patient_id: PATIENT_ID }),
  });
  return res.json();
}
