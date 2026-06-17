import {useEffect, useState} from "react";
import {BriefcaseBusiness, Languages, Mail, Phone, Search} from "lucide-react";
import {getLawyers} from "../utils/api";
import {CRIME_TYPES, STATES} from "../utils/constants";

export default function LawyerDirectory() {
  const [filters, setFilters] = useState({city: "", crime_type: "", language: ""});
  const [rows, setRows] = useState([]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function search(next = filters) {
    setLoading(true);
    setError("");
    try {
      setRows(await getLawyers(next));
    } catch (err) {
      setError(err.message);
      setRows([]);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    search();
  }, []);

  return (
    <main className="mx-auto max-w-7xl px-4 py-8">
      <h1 className="font-display text-4xl text-gold md:text-5xl">Verified Legal Help Directory</h1>
      <p className="mt-1 text-[var(--text-secondary)]">Official legal-aid and panel-advocate access points. No invented private lawyer names.</p>

      <section className="panel mt-6 grid gap-3 p-4 lg:grid-cols-[1fr_1fr_1fr_auto]">
        <input className="input" list="lawyer-city-list" placeholder="City or state" value={filters.city} onChange={event => setFilters({...filters, city: event.target.value})}/>
        <datalist id="lawyer-city-list">{STATES.map(state => <option key={state} value={state}/>)}</datalist>
        <select className="input" value={filters.crime_type} onChange={event => setFilters({...filters, crime_type: event.target.value})}>
          <option value="">Any specialization</option>
          {CRIME_TYPES.map(type => <option key={type} value={type}>{type}</option>)}
        </select>
        <select className="input" value={filters.language} onChange={event => setFilters({...filters, language: event.target.value})}>
          <option value="">Any language</option>
          {["English", "Hindi", "Marathi", "Tamil", "Telugu", "Bengali", "Gujarati", "Kannada", "Malayalam", "Punjabi", "Urdu"].map(lang => <option key={lang} value={lang}>{lang}</option>)}
        </select>
        <button className="btn-gold flex items-center justify-center gap-2" onClick={() => search()}><Search size={18}/> Search</button>
      </section>

      {error && <section className="panel mt-4 border-red-900 p-4 text-red-200">{error}</section>}
      <div className="mt-4 text-sm text-[var(--text-secondary)]">{loading ? "Searching..." : `${rows.length} verified entries shown`}</div>

      <section className="mt-4 grid gap-4 lg:grid-cols-3">
        {rows.map(lawyer => (
          <article className="panel p-4" key={lawyer.id}>
            <div className="flex items-start gap-3">
              <div className="rounded bg-[var(--bg-tertiary)] p-3 text-gold"><BriefcaseBusiness size={22}/></div>
              <div>
                <h2 className="font-display text-2xl text-gold">{lawyer.name}</h2>
                <p className="text-sm text-[var(--text-secondary)]">{lawyer.city}, {lawyer.state}</p>
              </div>
            </div>
            <p className="mt-4 text-sm">{lawyer.specialization}</p>
            <div className="mt-3 text-sm text-[var(--text-secondary)]">{lawyer.source_type} | {lawyer.bar_council_id}</div>
            <div className="mt-4 grid gap-2 text-sm">
              <a className="flex items-center gap-2 hover:text-gold" href={`tel:${lawyer.phone}`}><Phone size={16}/> {lawyer.phone}</a>
              <a className="flex items-center gap-2 hover:text-gold" href={`mailto:${lawyer.email}`}><Mail size={16}/> {lawyer.email}</a>
              <div className="flex items-center gap-2 text-[var(--text-secondary)]"><Languages size={16}/> {lawyer.languages_spoken.join(", ")}</div>
              {lawyer.source_url && <a className="text-gold underline-offset-4 hover:underline" href={lawyer.source_url} target="_blank" rel="noreferrer">Official source</a>}
            </div>
          </article>
        ))}
      </section>
    </main>
  );
}
