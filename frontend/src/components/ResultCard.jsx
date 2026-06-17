import {AlertTriangle, CheckCircle2, ShieldAlert} from "lucide-react";
import ConfidenceMeter from "./ConfidenceMeter";
import {useTranslation} from "react-i18next";

const severityTone = {
  heinous: "text-red-300 border-red-900/70 bg-red-950/25",
  serious: "text-orange-200 border-orange-900/70 bg-orange-950/20",
  moderate: "text-yellow-200 border-yellow-900/70 bg-yellow-950/20",
  minor: "text-green-200 border-green-900/70 bg-green-950/20",
};

export default function ResultCard({result}) {
  const {t} = useTranslation();
  const severityClass = severityTone[result.severity] || severityTone.moderate;
  return (
    <section className="panel overflow-hidden">
      <div className="border-b border-[var(--border-color)] bg-[rgba(201,168,76,0.06)] p-4">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div>
            <div className={`inline-flex items-center gap-2 rounded border px-3 py-1 text-sm ${result.is_crime ? "border-red-900/70 bg-red-950/25 text-red-200" : "border-green-900/70 bg-green-950/25 text-green-200"}`}>
              {result.is_crime ? <ShieldAlert size={16}/> : <CheckCircle2 size={16}/>}
              {result.is_crime ? t("results.crime_detected") : t("results.not_crime")}
            </div>
            <h2 className="mt-3 font-display text-3xl text-gold">{result.crime_type}</h2>
            <p className="mt-2 max-w-2xl text-sm leading-6 text-[var(--text-secondary)]">{result.legal_analysis}</p>
          </div>
          <ConfidenceMeter value={result.confidence}/>
        </div>
      </div>

      <div className="grid gap-4 p-4">
        <div className={`rounded border px-4 py-3 text-sm ${severityClass}`}>
          <div className="flex items-center gap-2 font-semibold"><AlertTriangle size={16}/> Severity</div>
          <div className="mt-1 capitalize">{result.severity}</div>
        </div>
      </div>
    </section>
  );
}
