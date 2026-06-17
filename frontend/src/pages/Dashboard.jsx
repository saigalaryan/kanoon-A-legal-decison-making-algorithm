import {useEffect, useMemo, useState} from "react";
import {Activity, Filter, ShieldCheck, TrendingUp} from "lucide-react";
import {getStats} from "../utils/api";
import {CRIME_TYPES, STATES} from "../utils/constants";
import {BarStats, CrimePieChart, InfoCard, StatCard, TrendChart} from "../components/StatCharts";
import HeatmapChart from "../components/HeatmapChart";
import SourceNotice from "../components/SourceNotice";

const sum = (rows, key) => rows.reduce((total, row) => total + Number(row[key] || 0), 0);

function groupBy(rows, key, limit = 10) {
  const map = new Map();
  rows.forEach(row => {
    const name = row[key] || "Unknown";
    const existing = map.get(name) || {cases_registered: 0, cases_chargesheeted: 0, cases_convicted: 0};
    existing[key] = name;
    existing.cases_registered += Number(row.cases_registered || 0);
    existing.cases_chargesheeted += Number(row.cases_chargesheeted || 0);
    existing.cases_convicted += Number(row.cases_convicted || 0);
    map.set(name, existing);
  });
  return [...map.values()].sort((a, b) => b.cases_registered - a.cases_registered).slice(0, limit);
}

function groupYear(rows) {
  return groupBy(rows, "year", 30).sort((a, b) => Number(a.year) - Number(b.year));
}

export default function Dashboard() {
  const [data, setData] = useState({rows: []});
  const [crimeType, setCrimeType] = useState("");
  const [state, setState] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    getStats({crime_type: crimeType || undefined, state: state || undefined})
      .then(setData)
      .catch(error => setData({error: error.message, rows: []}))
      .finally(() => setLoading(false));
  }, [crimeType, state]);

  const rows = data.rows || [];
  const yearwise = useMemo(() => groupYear(rows), [rows]);
  const topStates = useMemo(() => groupBy(rows, "state", 10), [rows]);
  const topCrimes = useMemo(() => groupBy(rows, "crime_type", 7), [rows]);
  const registered = sum(rows, "cases_registered");
  const chargesheeted = sum(rows, "cases_chargesheeted");
  const convicted = sum(rows, "cases_convicted");
  const hasProcessData = rows.some(row => Number(row.cases_chargesheeted || 0) || Number(row.cases_convicted || 0));
  const years = rows.map(row => Number(row.year || 0)).filter(Boolean);
  const yearRange = years.length ? `${Math.min(...years)}-${Math.max(...years)}` : "N/A";

  return (
    <main className="mx-auto max-w-7xl px-4 py-8">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="font-display text-4xl text-gold md:text-5xl">India Crime Statistics</h1>
          <p className="mt-1 text-[var(--text-secondary)]">Source: NCRB, Government of India</p>
        </div>
        <div className="flex items-center gap-2 text-sm text-[var(--text-secondary)]">
          <ShieldCheck size={18} className="text-green-300"/>
          {loading ? "Loading verified rows..." : `${rows.length.toLocaleString("en-IN")} source rows`}
        </div>
      </div>

      <section className="mt-6 grid gap-3 lg:grid-cols-[1fr_1fr_auto]">
        <label className="block">
          <span className="mb-2 flex items-center gap-2 text-sm font-semibold text-gold"><Filter size={16}/> Crime type</span>
          <select className="input" value={crimeType} onChange={event => setCrimeType(event.target.value)}>
            <option value="">All crime types</option>
            {CRIME_TYPES.map(type => <option key={type} value={type}>{type}</option>)}
          </select>
        </label>
        <label className="block">
          <span className="mb-2 block text-sm font-semibold text-gold">State or UT</span>
          <select className="input" value={state} onChange={event => setState(event.target.value)}>
            <option value="">All India</option>
            {STATES.map(name => <option key={name} value={name}>{name}</option>)}
          </select>
        </label>
        <button className="panel self-end px-4 py-3 text-sm text-[var(--text-secondary)] hover:border-gold" onClick={() => { setCrimeType(""); setState(""); }}>
          Reset
        </button>
      </section>

      {data.error && <section className="panel mt-4 border-red-900 p-4 text-red-200">{data.error}</section>}
      <div className="mt-4">
        <SourceNotice title="Dashboard Methodology">
          Figures are aggregated from the local normalized NCRB CSV returned by `/api/stats`.
          {data.metadata?.data_note ? ` ${data.metadata.data_note}` : " Blank numeric fields are treated as unavailable, not as zero."}
        </SourceNotice>
      </div>

      <section className="mt-6 grid gap-4 md:grid-cols-4">
        <StatCard label="Registered Cases" value={registered} subtext="Sum of NCRB rows in current filter"/>
        <InfoCard label="Year Range" value={yearRange} subtext="Available in local normalized file"/>
        <InfoCard label="Source Rows" value={rows.length.toLocaleString("en-IN")} subtext="City/state/category rows used"/>
        <section className="panel p-4">
          <div className="flex items-center gap-2 text-sm text-[var(--text-secondary)]"><TrendingUp size={16}/> Active View</div>
          <div className="mt-2 font-display text-2xl text-gold">{crimeType || "All Crimes"}</div>
          <div className="mt-1 text-xs text-[var(--text-secondary)]">{state || "All India"}</div>
        </section>
      </section>

      <section className="mt-6 grid gap-4 xl:grid-cols-2">
        <section className="panel p-4">
          <div className="mb-3 flex items-center gap-2 font-semibold"><Activity size={18} className="text-gold"/> Year Trend</div>
          <TrendChart data={yearwise} showProcess={hasProcessData}/>
          {!hasProcessData && <p className="mt-2 text-xs text-[var(--text-secondary)]">Chargesheet and conviction columns are blank in the bundled NCRB CSV, so the chart only shows registered cases.</p>}
        </section>
        <section className="panel p-4">
          <div className="mb-3 font-semibold">Top States</div>
          <BarStats data={topStates}/>
        </section>
      </section>

      <section className="mt-6 grid gap-4 xl:grid-cols-[0.85fr_1.15fr]">
        <section className="panel p-4">
          <div className="mb-3 font-semibold">Crime Mix</div>
          <CrimePieChart data={topCrimes}/>
        </section>
        <section className="panel p-4">
          <div className="mb-3 font-semibold">State Intensity</div>
          <HeatmapChart data={topStates}/>
        </section>
      </section>
    </main>
  );
}
