import {CheckCircle2, CircleAlert, ClipboardCheck} from "lucide-react";

export default function DosDonts({title, items = [], tone = "green"}) {
  const isRed = tone === "red";
  const Icon = isRed ? CircleAlert : title?.toLowerCase().includes("evidence") || title?.toLowerCase().includes("rights") ? ClipboardCheck : CheckCircle2;
  return (
    <section className="panel p-4">
      <h3 className={`mb-3 flex items-center gap-2 font-semibold ${isRed ? "text-red-300" : "text-green-300"}`}>
        <Icon size={18}/>
        {title}
      </h3>
      <ul className="space-y-2 text-sm">
        {items.map((item, index) => (
          <li key={index} className="flex gap-2 rounded border border-[var(--border-color)] bg-[rgba(255,255,255,0.02)] p-2.5">
            <span className={`mt-1 h-2 w-2 shrink-0 rounded-full ${isRed ? "bg-red-300" : "bg-green-300"}`}/>
            <span className="leading-6 text-[var(--text-primary)]">{item}</span>
          </li>
        ))}
      </ul>
    </section>
  );
}
