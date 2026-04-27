import React, { useState } from 'react';

export default function App() {
  const [query, setQuery] = useState('demo');
  const [results, setResults] = useState([]);

  async function run(kind) {
    const response = await fetch(`/api/search/${kind}?q=${encodeURIComponent(query)}`);
    setResults(await response.json());
  }

  return (
    <main>
      <h1>scenespark Studio</h1>
      <input value={query} onChange={(event) => setQuery(event.target.value)} />
      <button onClick={() => run('media')}>Search Media</button>
      <button onClick={() => run('script')}>Search Script</button>
      <pre>{JSON.stringify(results, null, 2)}</pre>
    </main>
  );
}

