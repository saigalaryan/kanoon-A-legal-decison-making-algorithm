const fmt = value => Number(value || 0).toLocaleString("en-IN");

export default function HeatmapChart({data = []}) {
  const max = Math.max(...data.map(item => Number(item.cases_registered || 0)), 1);
  return (
    <div className="grid gap-2 sm:grid-cols-2 lg:grid-cols-5">
      {data.map((item, index) => {
        const intensity = Math.max(0.16, Number(item.cases_registered || 0) / max);
        return (
          <article
            key={`${item.state || item.crime_type}-${index}`}
            className="rounded border border-[var(--border-color)] p-3"
            style={{background: `rgba(201,168,76,${0.08 + intensity * 0.28})`}}
          >
            <div className="truncate text-sm font-semibold">{item.state || item.crime_type}</div>
            <div className="mt-2 font-mono text-lg text-gold">{fmt(item.cases_registered)}</div>
            {item.year && <div className="text-xs text-[var(--text-secondary)]">{item.year}</div>}
          </article>
        );
      })}
    </div>
  );
}
