import {FileText, MapPin, Search, ShieldCheck} from "lucide-react";
import {CRIME_TYPES, STATES} from "../utils/constants";
import VoiceInput from "./VoiceInput";

export default function CrimeInputForm({form, setForm, onSubmit}) {
  const length = form.description.length;
  const enoughDetail = length >= 50;
  return (
    <form onSubmit={e => { e.preventDefault(); onSubmit(e); }} className="space-y-5">
      <div className="grid gap-4 lg:grid-cols-[1fr_260px]">
        <label className="block">
          <span className="mb-2 flex items-center gap-2 text-sm font-semibold text-gold"><FileText size={16}/> Incident description</span>
          <textarea
            className="input min-h-60 resize-y leading-7"
            minLength={50}
            maxLength={2000}
            value={form.description}
            onChange={e => setForm({...form, description: e.target.value})}
            placeholder="Write what happened, when, where, who was involved, threat/injury/loss, and what evidence you have."
          />
          <div className="mt-2 flex items-center justify-between gap-3 text-xs text-[var(--text-secondary)]">
            <span className={enoughDetail ? "text-green-300" : "text-yellow-200"}>{enoughDetail ? "Enough detail to analyze" : "Minimum 50 characters required"}</span>
            <span>{length}/2000</span>
          </div>
        </label>

        <aside className="panel-soft p-4">
          <h3 className="font-semibold text-gold">Better results need</h3>
          <ul className="mt-3 space-y-2 text-sm text-[var(--text-secondary)]">
            <li>Dates and approximate time</li>
            <li>Place, city, state</li>
            <li>Relationship to accused</li>
            <li>Evidence: CCTV, chats, bills, medical records</li>
            <li>Immediate danger or repeated conduct</li>
          </ul>
          <div className="mt-4">
            <VoiceInput language={form.language} onText={txt => setForm({...form, description: `${form.description} ${txt}`.trim()})}/>
          </div>
        </aside>
      </div>

      <section className="grid gap-4 md:grid-cols-3">
        <label className="block">
          <span className="mb-2 flex items-center gap-2 text-sm font-semibold text-gold"><Search size={16}/> Crime type</span>
          <select className="input" value={form.crime_type || ""} onChange={e => setForm({...form, crime_type: e.target.value})}>
            <option value="">Auto detect from incident</option>
            {CRIME_TYPES.map(x => <option key={x} value={x}>{x}</option>)}
          </select>
        </label>

        <label className="block">
          <span className="mb-2 flex items-center gap-2 text-sm font-semibold text-gold"><MapPin size={16}/> State or UT</span>
          <input
            className="input"
            list="state-or-ut-list"
            placeholder="Search state/UT"
            value={form.location_state}
            onChange={e => setForm({...form, location_state: e.target.value})}
          />
          <datalist id="state-or-ut-list">
            {STATES.map(x => <option key={x} value={x}/>)}
          </datalist>
        </label>

        <label className="block">
          <span className="mb-2 block text-sm font-semibold text-gold">City</span>
          <input className="input" placeholder="Optional city" value={form.location_city} onChange={e => setForm({...form, location_city: e.target.value})}/>
        </label>
      </section>

      <details className="panel-soft p-3">
        <summary className="cursor-pointer text-sm font-semibold text-gold">View all {STATES.length} states and UTs</summary>
        <div className="mt-3 grid gap-2 sm:grid-cols-2 lg:grid-cols-3">
          {STATES.map(x => (
            <button type="button" key={x} className="rounded border border-[var(--border-color)] px-3 py-2 text-left text-sm hover:border-gold" onClick={() => setForm({...form, location_state: x})}>
              {x}
            </button>
          ))}
        </div>
      </details>

      <div className="flex flex-wrap items-center justify-between gap-3 rounded border border-[var(--border-color)] bg-[rgba(39,174,96,0.06)] p-3">
        <div className="flex items-center gap-2 text-sm text-[var(--text-secondary)]">
          <ShieldCheck size={18} className="text-green-300"/>
          Local analysis works even when external AI/API keys are unavailable.
        </div>
        <button className="btn-gold px-6" disabled={!enoughDetail}>Analyze Case</button>
      </div>
    </form>
  );
}
