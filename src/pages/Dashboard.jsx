import { useEffect, useState } from "react";
import { healthCheck, ingestEmail, reprocessResumes, syncAts } from "../api";

export default function Dashboard() {
  const [status, setStatus] = useState("");
  const [health, setHealth] = useState("Checking backend...");
  const [isBusy, setIsBusy] = useState(false);

  useEffect(() => {
    healthCheck()
      .then((data) => setHealth(`Backend connected: ${data.service}`))
      .catch(() => setHealth("Backend not reachable. Start API on port 8000."));
  }, []);

  const runSync = async () => {
    setIsBusy(true);
    try {
      const res = await syncAts();
      setStatus(`${res.message} | Ingested: ${res.ingested}`);
    } catch (error) {
      setStatus(error.message || "ATS sync failed.");
    } finally {
      setIsBusy(false);
    }
  };

  const runEmail = async () => {
    setIsBusy(true);
    try {
      const res = await ingestEmail();
      setStatus(`${res.message} | Ingested: ${res.ingested}`);
    } catch (error) {
      setStatus(error.message || "Email ingestion failed.");
    } finally {
      setIsBusy(false);
    }
  };

  const runReprocess = async () => {
    setIsBusy(true);
    try {
      const res = await reprocessResumes();
      setStatus(`${res.message} | Reprocessed: ${res.reprocessed}`);
    } catch (error) {
      setStatus(error.message || "Resume reprocessing failed.");
    } finally {
      setIsBusy(false);
    }
  };

  return (
    <div className="card">
      <h2>Dashboard</h2>
      <p>Run mock ingestion pipelines for ATS and Gmail sources.</p>
      <p className="hint">{health}</p>
      <button onClick={runSync} disabled={isBusy}>
        Sync ATS
      </button>
      <button onClick={runEmail} disabled={isBusy}>
        Ingest Email
      </button>
      <button onClick={runReprocess} disabled={isBusy}>
        Reprocess Resumes
      </button>
      {status && <p>{status}</p>}
    </div>
  );
}
