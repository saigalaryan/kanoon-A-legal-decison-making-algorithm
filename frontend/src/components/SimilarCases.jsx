export default function SimilarCases({cases=[]}) {
  const sourceLabel = (item) => {
    const id = (item.case_id || "").toLowerCase();
    const url = (item.source_url || "").toLowerCase();
    if (id.startsWith("aws-") || url.includes("amazonaws.com")) return "AWS Open Data";
    if (id.startsWith("public-bail-")) return "Public judgment";
    if (id.startsWith("curated-") || url.includes("indiankanoon.org")) return "Source-linked";
    if (id.startsWith("demo-coverage-")) return "Coverage pattern";
    return "Local case data";
  };
  const real = cases.filter(c => !c.case_id?.startsWith("demo-coverage-"));
  const demo = cases.filter(c => c.case_id?.startsWith("demo-coverage-"));
  const typeCount = cases.reduce((map, item) => {
    const type = item.crime_type || "Related case";
    map[type] = (map[type] || 0) + 1;
    return map;
  }, {});
  return (
    <section className="panel p-4">
      <div className="mb-3 flex items-center justify-between gap-3">
        <h3 className="font-semibold">Case References ({cases.length})</h3>
        <span className="rounded border border-[var(--border-color)] px-2 py-1 text-xs text-[var(--text-secondary)]">{real.length} source-linked</span>
      </div>
      <div className="mb-3 flex flex-wrap gap-2">
        {Object.entries(typeCount).map(([type, count]) => (
          <span className="rounded border border-gold/30 bg-gold/10 px-2 py-1 text-xs text-gold" key={type}>{type} · {count}</span>
        ))}
      </div>
      {real.length === 0 && <p className="mb-3 text-sm text-[var(--text-secondary)]">No source-linked matching judgment is available in the local CSV for this exact fact pattern. Showing labelled coverage references instead.</p>}
      <div className="space-y-3">
        {[...real, ...demo].map(c => {
          const isCoverage = c.case_id?.startsWith("demo-coverage-");
          const label = sourceLabel(c);
          return (
            <article key={c.case_id} className="rounded border border-[var(--border-color)] p-3">
              <div className="flex flex-wrap items-start justify-between gap-2">
                <div className="font-semibold text-gold">{isCoverage ? c.case_name.replace("Demo Reference: ", "Coverage Pattern: ") : c.case_name}</div>
                <span className={`rounded px-2 py-1 text-xs ${isCoverage ? "bg-yellow-900/30 text-yellow-200" : "bg-green-900/30 text-green-200"}`}>{label}</span>
              </div>
              <div className="mt-2 flex flex-wrap gap-2 text-xs">
                <span className="rounded bg-black/20 px-2 py-1 text-[var(--text-secondary)]">{c.year} | {c.court} | {c.state}</span>
                <span className="rounded bg-gold/10 px-2 py-1 text-gold">{c.crime_type || "Related case"}</span>
                <span className="rounded bg-black/20 px-2 py-1 text-[var(--text-secondary)]">{Math.round(c.similarity * 100)}% match</span>
              </div>
              {!!c.ipc_sections?.length && (
                <div className="mt-2 flex flex-wrap gap-1">
                  {c.ipc_sections.slice(0, 5).map(section => <span className="rounded border border-[var(--border-color)] px-2 py-0.5 text-[11px] text-[var(--text-secondary)]" key={section}>Sec. {section}</span>)}
                </div>
              )}
              <p className="mt-2 text-sm">{c.summary}</p>
              {c.source_url && <a className="mt-2 inline-block text-sm text-gold underline-offset-4 hover:underline" href={c.source_url} target="_blank" rel="noreferrer">Open source</a>}
            </article>
          );
        })}
      </div>
    </section>
  );
}
