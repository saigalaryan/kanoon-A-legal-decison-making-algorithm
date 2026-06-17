import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

const gold = "#E8C96A";
const blue = "#4FA3D1";
const green = "#48C78E";
const red = "#E06B64";
const grid = "#21324A";
const text = "#A89F8C";
const colors = [gold, blue, green, red, "#9B7DE3", "#F2A65A", "#64D2C8"];

const fmt = value => Number(value || 0).toLocaleString("en-IN");

export function TrendChart({data = [], showProcess = true}) {
  return (
    <ResponsiveContainer width="100%" height={300}>
      <AreaChart data={data} margin={{top: 10, right: 16, left: 0, bottom: 0}}>
        <defs>
          <linearGradient id="registeredFill" x1="0" y1="0" x2="0" y2="1">
            <stop offset="5%" stopColor={gold} stopOpacity={0.45}/>
            <stop offset="95%" stopColor={gold} stopOpacity={0.02}/>
          </linearGradient>
        </defs>
        <CartesianGrid stroke={grid} strokeDasharray="3 3"/>
        <XAxis dataKey="year" stroke={text} tickLine={false}/>
        <YAxis stroke={text} tickFormatter={fmt} width={82}/>
        <Tooltip formatter={value => fmt(value)} contentStyle={{background: "#0D1421", border: `1px solid ${grid}`, borderRadius: 8}}/>
        <Legend/>
        <Area type="monotone" dataKey="cases_registered" name="Registered" stroke={gold} fill="url(#registeredFill)" strokeWidth={3}/>
        {showProcess && <Area type="monotone" dataKey="cases_chargesheeted" name="Chargesheeted" stroke={blue} fillOpacity={0} strokeWidth={2}/>}
        {showProcess && <Area type="monotone" dataKey="cases_convicted" name="Convicted" stroke={green} fillOpacity={0} strokeWidth={2}/>}
      </AreaChart>
    </ResponsiveContainer>
  );
}

export function BarStats({data = []}) {
  return (
    <ResponsiveContainer width="100%" height={300}>
      <BarChart data={data} margin={{top: 10, right: 16, left: 0, bottom: 30}}>
        <CartesianGrid stroke={grid} strokeDasharray="3 3"/>
        <XAxis dataKey="state" stroke={text} tickLine={false} interval={0} angle={-18} textAnchor="end" height={70}/>
        <YAxis stroke={text} tickFormatter={fmt} width={82}/>
        <Tooltip formatter={value => fmt(value)} contentStyle={{background: "#0D1421", border: `1px solid ${grid}`, borderRadius: 8}}/>
        <Bar dataKey="cases_registered" name="Registered cases" radius={[6, 6, 0, 0]}>
          {data.map((_, index) => <Cell key={index} fill={colors[index % colors.length]}/>)}
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  );
}

export function CrimePieChart({data = []}) {
  return (
    <ResponsiveContainer width="100%" height={280}>
      <PieChart>
        <Pie data={data} dataKey="cases_registered" nameKey="crime_type" innerRadius={58} outerRadius={96} paddingAngle={2}>
          {data.map((_, index) => <Cell key={index} fill={colors[index % colors.length]}/>)}
        </Pie>
        <Tooltip formatter={value => fmt(value)} contentStyle={{background: "#0D1421", border: `1px solid ${grid}`, borderRadius: 8}}/>
        <Legend/>
      </PieChart>
    </ResponsiveContainer>
  );
}

export function StatCard({label, value, subtext, tone = "gold"}) {
  const toneClass = tone === "red" ? "text-red-300" : tone === "green" ? "text-green-300" : "text-gold";
  return (
    <section className="panel p-4">
      <div className="text-sm text-[var(--text-secondary)]">{label}</div>
      <div className={`mt-2 font-display text-3xl ${toneClass}`}>{fmt(value)}</div>
      {subtext && <div className="mt-1 text-xs text-[var(--text-secondary)]">{subtext}</div>}
    </section>
  );
}

export function InfoCard({label, value, subtext}) {
  return (
    <section className="panel p-4">
      <div className="text-sm text-[var(--text-secondary)]">{label}</div>
      <div className="mt-2 font-display text-3xl text-gold">{value}</div>
      {subtext && <div className="mt-1 text-xs text-[var(--text-secondary)]">{subtext}</div>}
    </section>
  );
}
