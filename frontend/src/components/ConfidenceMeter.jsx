export default function ConfidenceMeter({value = 0}) {
  const pct = Math.round(value * 100);
  const radius = 34;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference - (pct / 100) * circumference;
  const tone = pct >= 80 ? "#48C78E" : pct >= 55 ? "#E8C96A" : "#E06B64";
  return (
    <div className="relative grid h-24 w-24 place-items-center">
      <svg className="-rotate-90" width="96" height="96" viewBox="0 0 96 96" aria-hidden="true">
        <circle cx="48" cy="48" r={radius} fill="none" stroke="#1E2D42" strokeWidth="8"/>
        <circle
          cx="48"
          cy="48"
          r={radius}
          fill="none"
          stroke={tone}
          strokeLinecap="round"
          strokeWidth="8"
          strokeDasharray={circumference}
          strokeDashoffset={offset}
        />
      </svg>
      <div className="absolute text-center">
        <div className="font-mono text-xl text-gold">{pct}%</div>
        <div className="text-[10px] uppercase tracking-wide text-[var(--text-secondary)]">match</div>
      </div>
    </div>
  );
}
