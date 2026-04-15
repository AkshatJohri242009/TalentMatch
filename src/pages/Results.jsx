import { useEffect, useMemo, useState } from "react";
import { matchCandidate, searchCandidates } from "../api";
import FiltersPanel from "../components/FiltersPanel";
import ResultsList from "../components/ResultsList";
import SearchBar from "../components/SearchBar";

const defaultJob = {
  title: "Full Stack Engineer",
  description: "Build APIs and React apps.",
  required_skills: ["Python", "FastAPI", "React", "PostgreSQL"],
  min_experience: 2,
  education_level: "Bachelor",
};

export default function Results({ initialCandidateId }) {
  const [query, setQuery] = useState("");
  const [semantic, setSemantic] = useState("");
  const [filters, setFilters] = useState({ skills: "", location: "", minExperience: "" });
  const [results, setResults] = useState([]);
  const [isSearching, setIsSearching] = useState(false);
  const [status, setStatus] = useState("");
  const [job, setJob] = useState(() => ({ ...defaultJob, required_skills: [...defaultJob.required_skills] }));
  const requiredSkillsValue = useMemo(
    () => (Array.isArray(job.required_skills) ? job.required_skills.join(", ") : job.required_skills),
    [job.required_skills]
  );

  const [matchingIds, setMatchingIds] = useState({});

  const runSearch = async () => {
    setIsSearching(true);
    setStatus("");
    try {
      const payload = {
        keyword: query || null,
        semantic_query: semantic || null,
        skills: filters.skills ? filters.skills.split(",").map((s) => s.trim()).filter(Boolean) : [],
        min_experience: filters.minExperience ? Number(filters.minExperience) : null,
        location: filters.location || null,
        top_k: 20,
      };
      const data = await searchCandidates(payload);
      setResults(data.results || []);
      setStatus(`Found ${(data.results || []).length} candidates.`);
    } catch (error) {
      setStatus(error.message || "Search failed.");
      setResults([]);
    } finally {
      setIsSearching(false);
    }
  };

  const computeMatch = async (candidateId) => {
    setMatchingIds((prev) => ({ ...prev, [candidateId]: true }));
    setStatus("");
    try {
      const normalizedJob = {
        ...job,
        required_skills: Array.isArray(job.required_skills)
          ? job.required_skills
          : String(job.required_skills)
              .split(",")
              .map((s) => s.trim())
              .filter(Boolean),
      };
      const match = await matchCandidate(candidateId, normalizedJob);
      setResults((prev) => prev.map((r) => (r.candidate_id === candidateId ? { ...r, match } : r)));
    } catch (error) {
      setStatus(error.message || "Match request failed.");
    } finally {
      setMatchingIds((prev) => ({ ...prev, [candidateId]: false }));
    }
  };

  useEffect(() => {
    runSearch();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  useEffect(() => {
    if (!initialCandidateId || results.length === 0) return;
    const found = results.some((r) => r.candidate_id === initialCandidateId);
    if (!found) setStatus(`Latest uploaded candidate #${initialCandidateId} not in current filter result.`);
  }, [initialCandidateId, results]);

  return (
    <>
      <SearchBar
        query={query}
        setQuery={setQuery}
        semantic={semantic}
        setSemantic={setSemantic}
        onSearch={runSearch}
        isSearching={isSearching}
      />
      <FiltersPanel filters={filters} setFilters={setFilters} />
      <div className="card">
        <h3>Job Description for Matching</h3>
        <p className="hint">Edit role criteria before computing match scores.</p>
        <input value={job.title} onChange={(e) => setJob((prev) => ({ ...prev, title: e.target.value }))} />
        <input
          value={requiredSkillsValue}
          onChange={(e) => setJob((prev) => ({ ...prev, required_skills: e.target.value }))}
          placeholder="Required skills comma separated"
        />
        <input
          type="number"
          value={job.min_experience}
          onChange={(e) => setJob((prev) => ({ ...prev, min_experience: Number(e.target.value || 0) }))}
          placeholder="Minimum experience"
        />
        <input
          value={job.education_level}
          onChange={(e) => setJob((prev) => ({ ...prev, education_level: e.target.value }))}
          placeholder="Education level"
        />
      </div>
      {status ? <p className="hint">{status}</p> : null}
      <ResultsList results={results} onMatch={computeMatch} matchingIds={matchingIds} />
    </>
  );
}
