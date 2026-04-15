const API_BASE = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

async function request(path, options = {}) {
  const res = await fetch(`${API_BASE}${path}`, options);
  let payload = null;
  try {
    payload = await res.json();
  } catch {
    payload = null;
  }
  if (!res.ok) {
    const message = payload?.detail || payload?.message || `Request failed (${res.status})`;
    throw new Error(message);
  }
  return payload;
}

export async function uploadResume(file) {
  const formData = new FormData();
  formData.append("file", file);
  return request("/upload-resume", { method: "POST", body: formData });
}

export async function searchCandidates(payload) {
  return request("/search", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}

export async function matchCandidate(candidateId, job) {
  return request("/match", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ candidate_id: candidateId, job }),
  });
}

export async function syncAts() {
  return request("/sync-ats", { method: "POST" });
}

export async function ingestEmail() {
  return request("/ingest-email", { method: "POST" });
}

export async function reprocessResumes() {
  return request("/reprocess-resumes", { method: "POST" });
}

export async function healthCheck() {
  return request("/health");
}
