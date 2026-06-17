import {useEffect, useMemo, useState} from "react";
import {FileText, Search, Trash2} from "lucide-react";
import {Link} from "react-router-dom";
import {downloadPdf, getHistory} from "../utils/api";
import {useSession} from "../hooks/useSession";

const HISTORY_KEY = "kanoon_case_history";

function localHistory() {
  try {
    return JSON.parse(localStorage.getItem(HISTORY_KEY) || "[]");
  } catch {
    return [];
  }
}

export default function CaseHistory() {
  const id = useSession();
  const [rows, setRows] = useState([]);
  const [query, setQuery] = useState("");

  useEffect(() => {
    const localRows = localHistory();
    setRows(localRows);
    getHistory(id)
      .then(remote => setRows([...localRows, ...(remote || [])].filter((item, index, arr) => arr.findIndex(x => x.analysis_id === item.analysis_id) === index)))
      .catch(() => setRows(localRows));
  }, [id]);

  const filtered = useMemo(() => {
    const needle = query.toLowerCase();
    return rows.filter(item => `${item.crime_type} ${item.legal_analysis} ${item.description || ""}`.toLowerCase().includes(needle));
  }, [rows, query]);

  async function savePdf(sessionId) {
    const blob = await downloadPdf(sessionId);
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `kanoon-${sessionId}.pdf`;
    a.click();
    URL.revokeObjectURL(url);
  }

  function clearHistory() {
    localStorage.removeItem(HISTORY_KEY);
    setRows([]);
  }

  return (
    <main className="mx-auto max-w-7xl px-4 py-8">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="font-display text-4xl text-gold md:text-5xl">Case History</h1>
          <p className="mt-1 text-[var(--text-secondary)]">Recent analyses saved on this browser.</p>
        </div>
        <button className="panel flex items-center gap-2 px-4 py-3 text-sm text-[var(--text-secondary)] hover:border-gold" onClick={clearHistory}>
          <Trash2 size={16}/> Clear
        </button>
      </div>

      <label className="relative mt-6 block">
        <Search className="absolute left-3 top-3.5 text-[var(--text-secondary)]" size={18}/>
        <input className="input pl-10" value={query} onChange={event => setQuery(event.target.value)} placeholder="Search crime type, summary, or incident text"/>
      </label>

      {!filtered.length && (
        <section className="panel mt-6 grid gap-4 p-6 text-center">
          <FileText className="mx-auto text-gold" size={42}/>
          <h2 className="font-display text-2xl text-gold">No saved cases yet</h2>
          <p className="text-[var(--text-secondary)]">Analyze a case and it will appear here automatically.</p>
          <Link className="btn-gold mx-auto inline-block" to="/analyze">Analyze a case</Link>
        </section>
      )}

      <section className="mt-6 grid gap-4 lg:grid-cols-2">
        {filtered.map(item => (
          <article className="panel p-4" key={item.analysis_id || item.session_id}>
            <div className="flex flex-wrap items-start justify-between gap-3">
              <div>
                <h2 className="font-display text-2xl text-gold">{item.crime_type}</h2>
                <p className="text-sm text-[var(--text-secondary)]">{item.saved_at ? new Date(item.saved_at).toLocaleString() : "Saved analysis"}</p>
              </div>
              <div className={item.severity === "heinous" ? "text-red-300" : "text-green-300"}>{item.severity}</div>
            </div>
            <p className="mt-3 text-sm text-[var(--text-secondary)]">{item.legal_analysis}</p>
            <div className="mt-3 flex flex-wrap gap-2">
              {(item.ipc_sections || []).slice(0, 6).map(section => <span className="rounded border border-[var(--border-color)] px-2 py-1 text-xs text-gold" key={section}>{section}</span>)}
            </div>
            {item.description && <p className="mt-3 line-clamp-2 text-xs text-[var(--text-secondary)]">{item.description}</p>}
            <div className="mt-4 flex gap-2">
              <button className="btn-gold px-3 py-2 text-sm" onClick={() => savePdf(item.session_id)}>PDF</button>
              <Link className="panel px-3 py-2 text-sm hover:border-gold" to={`/analyze?crime=${encodeURIComponent(item.crime_type)}`}>New Similar Case</Link>
            </div>
          </article>
        ))}
      </section>
    </main>
  );
}
