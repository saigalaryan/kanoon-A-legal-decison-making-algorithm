import {useState} from "react";
import {BarChart3, ClipboardList, Landmark, MapPinned} from "lucide-react";
import SimilarCases from "./SimilarCases";
import DosDonts from "./DosDonts";
import NearbyStations from "./NearbyStations";
import {BarStats, TrendChart} from "./StatCharts";
import LegalSections from "./LegalSections";

const tabs = [
  ["actions", "Actions", ClipboardList],
  ["cases", "Cases", Landmark],
  ["data", "Data", BarChart3],
  ["help", "Help", MapPinned],
];

export default function ResultTabs({result, labels}) {
  const [active, setActive] = useState("actions");

  return (
    <section className="panel overflow-hidden">
      <div className="flex gap-1 overflow-x-auto border-b border-[var(--border-color)] p-2">
        {tabs.map(([id, label, Icon]) => (
          <button
            key={id}
            className={`flex min-w-max items-center gap-2 rounded px-3 py-2 text-sm ${active === id ? "bg-gold/10 text-gold" : "text-[var(--text-secondary)] hover:text-gold"}`}
            onClick={() => setActive(id)}
          >
            <Icon size={16}/>
            {label}
          </button>
        ))}
      </div>

      <div className="p-4">
        {active === "actions" && (
          <div className="grid gap-4 lg:grid-cols-2">
            <div className="lg:col-span-2">
              <LegalSections sections={result.ipc_sections} descriptions={result.ipc_descriptions} crimeType={result.crime_type}/>
            </div>
            <DosDonts title="Do within 24 hours" items={result.time_sensitive_actions} tone="red"/>
            <DosDonts title={labels.dos} items={result.dos}/>
            <DosDonts title={labels.donts} items={result.donts} tone="red"/>
            <DosDonts title="Evidence" items={result.evidence_to_preserve}/>
            <div className="lg:col-span-2">
              <DosDonts title="Rights" items={result.applicable_rights}/>
            </div>
          </div>
        )}

        {active === "cases" && <SimilarCases cases={result.similar_cases}/>}

        {active === "data" && (
          <div className="grid gap-4 xl:grid-cols-2">
            <section className="panel-soft p-4">
              <h3 className="mb-3 font-semibold">NCRB Year Trend</h3>
              <TrendChart data={result.statistics.yearwise}/>
            </section>
            <section className="panel-soft p-4">
              <h3 className="mb-3 font-semibold">Top States</h3>
              <BarStats data={result.statistics.top_states}/>
            </section>
          </div>
        )}

        {active === "help" && <NearbyStations/>}
      </div>
    </section>
  );
}
