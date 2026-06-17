import {AlertTriangle, HeartPulse, Phone, Shield, Siren} from "lucide-react";
import NearbyStations from "../components/NearbyStations";

const contacts = [
  ["Emergency Response", "112", Siren, "Immediate danger, assault, accident, fire, or urgent rescue"],
  ["Police", "100", Shield, "Police help and FIR/complaint assistance"],
  ["Women Helpline", "1091", Phone, "Women safety, harassment, domestic violence"],
  ["Cyber Crime", "1930", AlertTriangle, "Online fraud, UPI/bank fraud, cyber harassment"],
  ["Childline", "1098", HeartPulse, "Child safety, POCSO, missing child, abuse"],
];

export default function EmergencyHelp() {
  return (
    <main className="mx-auto max-w-7xl px-4 py-8">
      <h1 className="font-display text-4xl text-gold md:text-5xl">Emergency Help</h1>
      <p className="mt-1 text-[var(--text-secondary)]">Tap to call. Use live location below for nearby police stations.</p>

      <section className="mt-6 grid gap-4 md:grid-cols-2 xl:grid-cols-5">
        {contacts.map(([name, phone, Icon, detail]) => (
          <a className="panel p-4 hover:border-gold" href={`tel:${phone}`} key={phone}>
            <Icon className="text-gold" size={28}/>
            <div className="mt-4 font-semibold">{name}</div>
            <div className="font-display text-3xl text-gold">{phone}</div>
            <p className="mt-2 text-xs text-[var(--text-secondary)]">{detail}</p>
          </a>
        ))}
      </section>

      <section className="mt-6 grid gap-4 lg:grid-cols-[0.9fr_1.1fr]">
        <section className="panel p-4">
          <h2 className="font-display text-2xl text-gold">First 10 Minutes</h2>
          <ul className="mt-4 space-y-3 text-sm text-[var(--text-secondary)]">
            <li>Move to a safer, public, or locked place if possible.</li>
            <li>Call 112 if danger is active or the accused is nearby.</li>
            <li>Do not destroy clothes, messages, CCTV information, or device data.</li>
            <li>For cyber fraud, call 1930 before the money moves further.</li>
            <li>For child safety, call 1098 and preserve the child's privacy.</li>
          </ul>
        </section>
        <NearbyStations/>
      </section>
    </main>
  );
}
