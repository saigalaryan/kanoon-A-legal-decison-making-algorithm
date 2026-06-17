import {motion} from "framer-motion";
import {Brain,Database,Mic,Scale,ShieldCheck} from "lucide-react";
import {Link} from "react-router-dom";
import SourceNotice from "../components/SourceNotice";

export default function Home(){
  return <main>
    <section className="mx-auto grid min-h-[78vh] max-w-7xl place-items-center px-4 py-10 text-center">
      <Scale className="scales mx-auto h-28 w-28 text-gold"/>
      <motion.h1 initial={{opacity:0,y:20}} animate={{opacity:1,y:0}} className="gold-text font-display text-6xl md:text-7xl">KANOON</motion.h1>
      <p className="mt-3 text-xl text-[var(--text-secondary)]">Know Your Rights. Seek Justice.</p>
      <div className="mt-8 flex flex-wrap justify-center gap-4 text-sm text-[var(--text-secondary)]">
        <span>Legal triage</span>
        <span>Case references</span>
        <span>Location-aware help</span>
      </div>
      <Link className="btn-gold mt-8 inline-block" to="/analyze">Analyze Your Case</Link>
    </section>
    <section className="mx-auto grid max-w-7xl gap-4 px-4 py-10 md:grid-cols-4">
      {[[Mic,"Describe Incident"],[Brain,"Analyze Legal Patterns"],[Database,"Retrieve Sources"],[Scale,"Get Legal Roadmap"]].map(([Icon,text])=><div className="panel p-5" key={text}><Icon className="mb-3 text-gold"/><h3 className="font-semibold">{text}</h3></div>)}
    </section>
    <section className="mx-auto max-w-7xl px-4 pb-6">
      <SourceNotice>
        KANOON separates source-backed data from unavailable fields. Where the bundled dataset lacks a value,
        the dashboard marks it as unavailable instead of pretending it is zero.
      </SourceNotice>
    </section>
    <section className="mx-auto max-w-7xl px-4 pb-24">
      <div className="panel p-5 text-center">
        <h2 className="font-display text-2xl text-gold">Start with the facts</h2>
        <p className="mx-auto mt-2 max-w-2xl text-[var(--text-secondary)]">Describe what happened in your own words. The report will map legal sections, similar cases, DOs/DON'Ts, evidence, and nearby help after analysis.</p>
        <Link className="btn-gold mt-5 inline-block" to="/analyze">Open Analyzer</Link>
      </div>
    </section>
    <div className="fixed bottom-0 left-0 right-0 border-t border-red-900 bg-[#4b1111]/95 p-3 text-center font-semibold"><ShieldCheck className="mr-2 inline text-red-200" size={16}/>Need immediate help? Call 112</div>
  </main>;
}
