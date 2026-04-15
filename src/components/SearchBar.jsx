export default function SearchBar({ query, setQuery, onSearch, semantic, setSemantic, isSearching }) {
  const onSubmit = (e) => {
    e.preventDefault();
    onSearch();
  };

  return (
    <form className="card" onSubmit={onSubmit}>
      <h3>Search Candidates</h3>
      <input
        placeholder="Keyword search (name/role/education)"
        value={query}
        onChange={(e) => setQuery(e.target.value)}
      />
      <input
        placeholder="Semantic query (optional)"
        value={semantic}
        onChange={(e) => setSemantic(e.target.value)}
      />
      <button type="submit" disabled={isSearching}>
        {isSearching ? "Searching..." : "Search"}
      </button>
    </form>
  );
}
