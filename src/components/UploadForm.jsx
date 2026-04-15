import { useState } from "react";
import { uploadResume } from "../api";

export default function UploadForm({ onUploaded }) {
  const [file, setFile] = useState(null);
  const [status, setStatus] = useState("");
  const [isUploading, setIsUploading] = useState(false);

  const submit = async (e) => {
    e.preventDefault();
    if (!file) return;
    setIsUploading(true);
    setStatus("Uploading...");
    try {
      const data = await uploadResume(file);
      setStatus(`Uploaded candidate ID: ${data.candidate_id}`);
      onUploaded?.(data.candidate_id);
    } catch (error) {
      setStatus(error.message || "Upload failed.");
    } finally {
      setIsUploading(false);
    }
  };

  return (
    <form onSubmit={submit} className="card">
      <h3>Upload Resume</h3>
      <p className="hint">Supported formats: PDF, DOC, DOCX, TXT.</p>
      <input type="file" accept=".pdf,.doc,.docx,.txt" onChange={(e) => setFile(e.target.files?.[0] || null)} />
      <button type="submit" disabled={!file || isUploading}>
        {isUploading ? "Uploading..." : "Upload"}
      </button>
      {status && <p>{status}</p>}
    </form>
  );
}
