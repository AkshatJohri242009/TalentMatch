export default function ResultsList({ results, onMatch, matchingIds = {} }) {
  return (
    <div className="card">
      <h3>Results</h3>
      {results.length === 0 ? <p>No candidates found.</p> : null}
      {results.map((r) => (
        <div key={r.candidate_id} className="result-item">
          <p>
            <strong>{r.candidate_name}</strong> | {r.location} | {r.years_experience} yrs
          </p>
          <p>Skills: {(r.skills || []).join(", ")}</p>
          <p>{r.experience_summary}</p>
          <p className="hint">Candidate ID: {r.candidate_id}</p>
          <button onClick={() => onMatch(r.candidate_id)} disabled={!!matchingIds[r.candidate_id]}>
            {matchingIds[r.candidate_id] ? "Computing..." : "Compute Match %"}
          </button>
          {r.match && (
            <p>
              Match: <strong>{r.match.match_percentage}%</strong> | Overlap:{" "}
              {(r.match.skill_overlap || []).join(", ")} | {r.match.explanation}
            </p>
          )}
        </div>
      ))}
    </div>
  );
}
