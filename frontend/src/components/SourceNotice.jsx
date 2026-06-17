import {ShieldCheck} from "lucide-react";

export default function SourceNotice({title = "Source Transparency", children}) {
  return (
    <section className="panel border-gold/30 bg-[rgba(201,168,76,0.06)] p-4">
      <div className="flex items-start gap-3">
        <ShieldCheck className="mt-0.5 shrink-0 text-gold" size={20}/>
        <div>
          <h2 className="font-semibold text-gold">{title}</h2>
          <div className="mt-1 text-sm leading-6 text-[var(--text-secondary)]">{children}</div>
        </div>
      </div>
    </section>
  );
}
