export default function IPCSectionBadge({section, title}) {
  return (
    <span title={title} className="inline-flex items-center gap-2 rounded border border-gold/60 bg-gold/10 px-3 py-1.5 font-mono text-sm text-gold">
      <span className="h-1.5 w-1.5 rounded-full bg-gold"/>
      {section}
    </span>
  );
}
