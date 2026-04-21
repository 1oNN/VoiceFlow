const BASE = process.env.NEXT_PUBLIC_BACKEND_URL || "http://localhost:8000";

export async function getColumns(api_key) {
  const res = await fetch(`${BASE}/api/columns`, {
    headers: api_key ? { "x-retell-key": api_key } : {},
  });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export async function startRun(payload) {
  const res = await fetch(`${BASE}/api/run`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export async function getProgress(job_id) {
  const res = await fetch(`${BASE}/api/progress/${job_id}`);
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export async function getSummary(job_id) {
  const res = await fetch(`${BASE}/api/summary/${job_id}`);
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export function subscribeLogs(job_id, onLine) {
  const es = new EventSource(`${BASE}/api/logs/${job_id}`);
  es.onmessage = (e) => onLine(e.data);
  es.onerror = () => {
    // ignore, usually just server close
  };
  return () => es.close();
}

export async function cancelJob(job_id) {
  const res = await fetch(`${BASE}/api/cancel/${job_id}`, { method: "POST" });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}
