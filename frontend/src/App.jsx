import { useEffect, useState } from "react";

const API = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

const EXAMPLES = [
  "What does 'Got exception while serving blk' mean and what should I check?",
  "How do I stop brute-force root password attempts over SSH?",
  "How do I tell if a failed test is caused by the product or the environment?",
];

export default function App() {
  const [question, setQuestion] = useState("");
  const [docType, setDocType] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [stored, setStored] = useState([]);

  useEffect(() => {
    fetch(`${API}/stats`)
      .then((res) => (res.ok ? res.json() : { stored: [] }))
      .then((data) => setStored(data.stored))
      .catch(() => setStored([]));
  }, []);

  async function ask(e) {
    e.preventDefault();
    setLoading(true);
    setError("");
    setResult(null);
    try {
      const res = await fetch(`${API}/ask`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question, doc_type: docType || null }),
      });
      if (!res.ok) throw new Error(`API error ${res.status}`);
      setResult(await res.json());
    } catch (err) {
      setError(`${err.message}. Is the API running on ${API}?`);
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="page">
      <header>
        <h1>Test-Log Troubleshooting Assistant</h1>
        <p className="muted">
          Ask about a failure. Answers come only from the indexed docs and test logs, with sources.
          {stored.length > 0 && (
            <> Indexed: {stored.map((s) => `${s.files} ${s.doc_type} files (${s.chunks} chunks)`).join(", ")}.</>
          )}
        </p>
      </header>

      <form onSubmit={ask} className="card">
        <textarea
          rows={3}
          placeholder="Describe the failure or paste an error line…"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
        />
        <div className="row">
          <select value={docType} onChange={(e) => setDocType(e.target.value)}>
            <option value="">Docs and logs</option>
            <option value="doc">Docs only</option>
            <option value="log">Logs only</option>
          </select>
          <button disabled={loading || question.trim().length < 3}>
            {loading ? "Thinking…" : "Ask"}
          </button>
        </div>
        <div className="examples">
          {EXAMPLES.map((ex) => (
            <button type="button" key={ex} className="chip" onClick={() => setQuestion(ex)}>
              {ex}
            </button>
          ))}
        </div>
      </form>

      {error && <p className="error">{error}</p>}

      {result && (
        <section className="card">
          <h2>Answer</h2>
          <p className="answer">{result.answer}</p>
          <h3>Sources</h3>
          <ol className="sources">
            {result.sources.map((s, i) => (
              <li key={`${s.source}-${s.chunk_index}`}>
                <div>
                  <b>[{i + 1}] {s.source}</b>{" "}
                  <span className="muted">
                    {s.doc_type} · chunk {s.chunk_index} · similarity {s.score}
                  </span>
                </div>
                <pre>{s.content.length > 400 ? `${s.content.slice(0, 400)}…` : s.content}</pre>
              </li>
            ))}
          </ol>
        </section>
      )}
    </main>
  );
}
