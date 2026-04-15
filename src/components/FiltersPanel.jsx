export default function FiltersPanel({ filters, setFilters }) {
  const update = (key, value) => setFilters((prev) => ({ ...prev, [key]: value }));
  const clear = () => setFilters({ skills: "", location: "", minExperience: "" });

  return (
    <div className="card">
      <h3>Filters</h3>
      <input
        placeholder="Skills comma separated"
        value={filters.skills}
        onChange={(e) => update("skills", e.target.value)}
      />
      <input
        placeholder="Location"
        value={filters.location}
        onChange={(e) => update("location", e.target.value)}
      />
      <input
        type="number"
        placeholder="Min experience"
        value={filters.minExperience}
        onChange={(e) => update("minExperience", e.target.value)}
      />
      <button type="button" onClick={clear}>
        Clear Filters
      </button>
    </div>
  );
}
