import {useState} from "react";
import {useTranslation} from "react-i18next";
import {ArrowLeft, Languages as LanguagesIcon, RotateCcw, Scale} from "lucide-react";
import {LANGUAGES} from "../utils/constants";
import {useAnalysis} from "../hooks/useAnalysis";
import CrimeInputForm from "../components/CrimeInputForm";
import LoadingScreen from "../components/LoadingScreen";
import ResultCard from "../components/ResultCard";
import PDFDownload from "../components/PDFDownload";
import ResultTabs from "../components/ResultTabs";

export default function Analyze() {
  const {t, i18n} = useTranslation();
  const initialCrime = new URLSearchParams(window.location.search).get("crime") || "";
  const [step, setStep] = useState(1);
  const [uiError, setUiError] = useState("");
  const [form, setForm] = useState({
    description: "",
    language: i18n.language,
    crime_type: initialCrime,
    location_state: "",
    location_city: "",
  });
  const {loading, result, error, submit} = useAnalysis();

  async function onSubmit(e) {
    e?.preventDefault?.();
    setUiError("");
    setStep(4);
    try {
      await submit(form);
      setStep(5);
    } catch (err) {
      setUiError(err.message || "Analysis failed");
      setStep(2);
    }
  }

  if (loading) {
    return <LoadingScreen message="Analyzing with real legal data" progress={70}/>;
  }

  if (result) {
    return (
      <main className="mx-auto max-w-7xl px-4 py-6">
        <section className="mb-5 flex flex-wrap items-center justify-between gap-3">
          <div>
            <div className="eyebrow">Analysis complete</div>
            <h1 className="font-display text-3xl text-gold md:text-4xl">Legal Triage Report</h1>
          </div>
          <div className="flex gap-2">
            <PDFDownload sessionId={result.session_id}/>
            <button className="btn-ghost inline-flex items-center gap-2" onClick={() => location.reload()}><RotateCcw size={17}/> New</button>
          </div>
        </section>
        <div className="grid gap-4 xl:grid-cols-[390px_1fr]">
          <ResultCard result={result}/>
          <ResultTabs result={result} labels={{dos: t("results.dos"), donts: t("results.donts")}}/>
        </div>
      </main>
    );
  }

  return (
    <main className="mx-auto max-w-5xl px-4 py-8">
      <section className="mb-6 grid gap-4 md:grid-cols-[1fr_auto]">
        <div>
          <div className="eyebrow">KANOON analysis workflow</div>
          <h1 className="font-display text-4xl text-gold">Describe the incident</h1>
          <p className="mt-2 max-w-2xl text-[var(--text-secondary)]">Choose a language, write the facts, and get section matching, case references, evidence guidance, and a PDF-ready report.</p>
        </div>
        <div className="panel-soft flex items-center gap-3 px-4 py-3">
          <Scale className="text-gold"/>
          <div className="text-sm text-[var(--text-secondary)]">Source-bound legal information</div>
        </div>
      </section>

      <div className="mb-6 grid gap-2 sm:grid-cols-3">
        {["Language", "Incident", "Report"].map((label, index) => (
          <div key={label} className={`rounded border p-3 text-sm ${step >= index + 1 ? "border-gold/60 bg-gold/10 text-gold" : "border-[var(--border-color)] text-[var(--text-secondary)]"}`}>
            {index + 1}. {label}
          </div>
        ))}
      </div>
      {(uiError || error) && (
        <section className="panel mb-4 border-red-900 p-4 text-red-200">
          <h2 className="font-semibold">Analysis failed</h2>
          <p className="mt-1 text-sm">{uiError || error}</p>
          <button className="btn-gold mt-3" onClick={() => setStep(2)}>Edit incident</button>
        </section>
      )}
      {step === 1 && (
        <section className="panel p-5">
          <h2 className="section-title flex items-center gap-2"><LanguagesIcon size={24}/> {t("analyze.step1")}</h2>
          <div className="mt-4 grid grid-cols-2 gap-3 sm:grid-cols-3">
            {LANGUAGES.map(([c, n]) => (
              <button
                className="panel p-3 hover:border-gold"
                key={c}
                onClick={() => {
                  i18n.changeLanguage(c);
                  setForm({...form, language: c});
                  setStep(2);
                }}
              >
                {n}
              </button>
            ))}
          </div>
        </section>
      )}
      {step === 2 && (
        <section className="panel p-5">
          <button className="btn-ghost mb-4 inline-flex items-center gap-2 text-sm" onClick={() => setStep(1)}><ArrowLeft size={16}/> Language</button>
          <CrimeInputForm form={form} setForm={setForm} onSubmit={onSubmit}/>
        </section>
      )}
      {step === 4 && (
        <section className="panel p-5 text-center">
          <h2 className="font-display text-2xl text-gold">Preparing analysis</h2>
          <p className="mt-2 text-[var(--text-secondary)]">If this takes too long, go back and try again.</p>
          <button className="btn-gold mt-4" onClick={() => setStep(2)}>Back</button>
        </section>
      )}
    </main>
  );
}
