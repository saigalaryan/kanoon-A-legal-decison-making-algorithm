import {BookOpenCheck} from "lucide-react";

function sectionLabel(section = "") {
  const value = String(section).trim();
  if (!value) return "Section";
  if (value.toUpperCase().includes("SC/ST")) return value;
  if (["20", "21", "22"].includes(value)) return `NDPS Act ${value}`;
  if (["25", "27"].includes(value)) return `Arms Act ${value}`;
  if (["43", "66", "66B", "66C", "66D", "66E", "66F", "67", "67A", "72", "72A"].includes(value)) return `IT Act ${value}`;
  if (["3", "4", "5", "6", "7", "8", "11", "12"].includes(value)) return `POCSO Act ${value}`;
  return `IPC ${value}`;
}

export default function LegalSections({sections = [], descriptions = [], crimeType = ""}) {
  return (
    <section className="panel-soft p-4">
      <div className="mb-3 flex items-center gap-2">
        <BookOpenCheck size={18} className="text-gold"/>
        <div>
          <h3 className="font-semibold">Applicable IPC / Act Sections</h3>
          <p className="text-xs text-[var(--text-secondary)]">{crimeType || "Detected offence"} section mapping from local legal data.</p>
        </div>
      </div>
      <div className="grid gap-3 md:grid-cols-2">
        {sections.length ? sections.map((section, index) => (
          <article className="rounded border border-[var(--border-color)] bg-black/10 p-3" key={`${section}-${index}`}>
            <div className="text-sm font-semibold text-gold">{sectionLabel(section)}</div>
            <p className="mt-1 text-sm leading-6 text-[var(--text-secondary)]">{descriptions[index] || "Section matched from case facts and crime type."}</p>
          </article>
        )) : (
          <p className="text-sm text-[var(--text-secondary)]">No specific IPC/Act section was confidently mapped for this input.</p>
        )}
      </div>
    </section>
  );
}
