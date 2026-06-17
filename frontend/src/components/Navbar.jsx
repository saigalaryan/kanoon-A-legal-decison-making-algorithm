import {NavLink} from "react-router-dom";
import {Scale} from "lucide-react";
import {useTranslation} from "react-i18next";
import LanguageSelector from "./LanguageSelector";

export default function Navbar() {
  const {t} = useTranslation();
  const links = [
    ["/", t("nav.home")],
    ["/analyze", t("nav.analyze")],
    ["/dashboard", t("nav.dashboard")],
    ["/lawyers", t("nav.lawyers")],
    ["/emergency", t("nav.emergency")],
    ["/history", t("nav.history")],
  ];
  return (
    <nav className="sticky top-0 z-40 border-b border-[var(--border-color)] bg-[#050A14ee] backdrop-blur">
      <div className="mx-auto flex max-w-7xl flex-wrap items-center gap-2 px-4 py-3">
        <NavLink to="/" className="mr-auto flex items-center gap-2 font-display text-2xl text-gold" aria-label="KANOON home">
          <Scale/>KANOON
        </NavLink>
        {links.map(([to, label]) => (
          <NavLink className="nav-link text-sm text-[var(--text-secondary)] hover:text-gold" key={to} to={to}>
            {label}
          </NavLink>
        ))}
        <LanguageSelector/>
      </div>
    </nav>
  );
}
