import { useState } from "react";
import Dashboard from "./pages/Dashboard";
import Results from "./pages/Results";
import Upload from "./pages/Upload";

export default function App() {
  const [page, setPage] = useState("dashboard");
  const [lastUploadedCandidateId, setLastUploadedCandidateId] = useState(null);
  const tabs = [
    { id: "dashboard", label: "Dashboard" },
    { id: "upload", label: "Upload Resume" },
    { id: "results", label: "Search & Match" },
  ];

  return (
    <div className="container">
      <header className="hero card glass">
        <h1>TalentMatch AI</h1>
        <p className="subtitle">AI-powered talent search, resume parsing, and candidate matching.</p>
      </header>
      <nav className="tabs card glass">
        {tabs.map((tab) => (
          <button
            key={tab.id}
            onClick={() => setPage(tab.id)}
            className={page === tab.id ? "tab-btn active" : "tab-btn"}
          >
            {tab.label}
          </button>
        ))}
      </nav>
      {lastUploadedCandidateId ? (
        <p className="hint">Latest uploaded candidate ID: {lastUploadedCandidateId}</p>
      ) : null}
      {page === "dashboard" && <Dashboard />}
      {page === "upload" && (
        <Upload
          onUploaded={(candidateId) => {
            setLastUploadedCandidateId(candidateId);
            setPage("results");
          }}
        />
      )}
      {page === "results" && <Results initialCandidateId={lastUploadedCandidateId} />}
    </div>
  );
}
