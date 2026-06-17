import {Database, FileSearch, Languages, MapPinned, Scale, ShieldCheck} from "lucide-react";
import SourceNotice from "../components/SourceNotice";

const modules = [
  [FileSearch, "Crime Classification", "Rules plus retrieval classify incident descriptions into configured Indian offence categories."],
  [Database, "Source Data", "NCRB rows, IPC/IT/POCSO section CSVs, curated court-reference datasets, and police-station data."],
  [Languages, "Multilingual Flow", "Input language is detected, analysed in English where needed, then returned in the requested language."],
  [MapPinned, "Location Help", "Browser GPS and backend police-station CSV are combined to show nearby emergency help."],
];

export default function About() {
  return (
    <main className="mx-auto max-w-7xl px-4 py-8">
      <section className="grid gap-6 lg:grid-cols-[0.9fr_1.1fr]">
        <div>
          <div className="flex items-center gap-3 text-gold">
            <Scale size={36}/>
            <h1 className="font-display text-4xl md:text-5xl">About KANOON</h1>
          </div>
          <p className="mt-4 max-w-2xl text-lg leading-8 text-[var(--text-secondary)]">
            KANOON is a source-bound Indian legal information system for crime triage, legal section matching,
            similar case retrieval, safety guidance, PDF reporting, and local help discovery.
          </p>
        </div>
        <SourceNotice title="Academic Scope">
          This project gives structured legal information and safety steps. It is not a lawyer, police officer,
          or court authority. Every result should be verified with police, legal aid, or a qualified advocate.
        </SourceNotice>
      </section>

      <section className="mt-8 grid gap-4 md:grid-cols-2 xl:grid-cols-4">
        {modules.map(([Icon, title, text]) => (
          <article className="panel p-4" key={title}>
            <Icon className="text-gold" size={26}/>
            <h2 className="mt-4 font-semibold">{title}</h2>
            <p className="mt-2 text-sm leading-6 text-[var(--text-secondary)]">{text}</p>
          </article>
        ))}
      </section>

      <section className="mt-8 grid gap-4 lg:grid-cols-3">
        <article className="panel p-5">
          <ShieldCheck className="text-green-300"/>
          <h2 className="mt-3 font-display text-2xl text-gold">What Is Real</h2>
          <ul className="mt-3 space-y-2 text-sm text-[var(--text-secondary)]">
            <li>NCRB rows are loaded from the bundled normalized CSV.</li>
            <li>Legal-aid entries point to official NALSA/SLSA access routes.</li>
            <li>PDF output is generated from the actual analysis response.</li>
          </ul>
        </article>
        <article className="panel p-5">
          <h2 className="font-display text-2xl text-gold">Known Limits</h2>
          <ul className="mt-3 space-y-2 text-sm text-[var(--text-secondary)]">
            <li>Some NCRB process columns are unavailable in the local file.</li>
            <li>Nearby station quality depends on GPS permission and map/CSV coverage.</li>
            <li>Similar cases are references, not predictions of outcome.</li>
          </ul>
        </article>
        <article className="panel p-5">
          <h2 className="font-display text-2xl text-gold">Evaluation Points</h2>
          <ul className="mt-3 space-y-2 text-sm text-[var(--text-secondary)]">
            <li>Broad crime-type coverage with repeatable test cases.</li>
            <li>Multilingual answer flow and Unicode PDF support.</li>
            <li>Transparent fallback when external APIs are unavailable.</li>
          </ul>
        </article>
      </section>
    </main>
  );
}
