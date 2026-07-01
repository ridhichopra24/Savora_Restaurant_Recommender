import { useRecommendations } from "../hooks/useRecommendations.js";
import { api } from "../services/api.js";
import { Loading, ErrorBox } from "../components/States.jsx";
import {
  BarChart, Bar, PieChart, Pie, Cell, XAxis, YAxis, Tooltip,
  ResponsiveContainer, CartesianGrid,
} from "recharts";

const COLORS = ["#e8a13a", "#3d1f2e", "#5a2e44", "#c9821c", "#a8693f", "#7d4a37"];

function Card({ title, children }) {
  return (
    <div className="rounded-2xl bg-white p-5 shadow-sm ring-1 ring-black/5">
      <h3 className="mb-3 text-sm font-semibold uppercase tracking-wide text-aubergine/70">
        {title}
      </h3>
      {children}
    </div>
  );
}

function Stat({ label, value }) {
  return (
    <div className="rounded-2xl bg-aubergine p-5 text-cream">
      <p className="text-xs uppercase tracking-wide text-cream/60">{label}</p>
      <p className="mt-1 text-3xl font-bold">{value}</p>
    </div>
  );
}

export default function Dashboard() {
  const { data, loading, error, reload } = useRecommendations(() => api.dashboard(), []);
  const d = data[0];

  if (loading) return <div className="mx-auto max-w-7xl px-4 py-8"><Loading label="Loading analytics..." /></div>;
  if (error) return <div className="mx-auto max-w-7xl px-4 py-8"><ErrorBox message={error} onRetry={reload} /></div>;
  if (!d) return null;

  const cuisines = d.top_cuisines || [];
  const restaurants = d.top_restaurants || [];
  const sentiment = Object.entries(d.sentiment_distribution || {}).map(([name, value]) => ({ name, value }));
  const interactions = Object.entries(d.interaction_distribution || {}).map(([name, value]) => ({ name, value }));

  return (
    <div className="mx-auto max-w-7xl px-4 py-8">
      <header className="mb-8">
        <p className="text-xs font-semibold uppercase tracking-widest text-saffron-dark">Admin</p>
        <h1 className="text-3xl font-bold text-aubergine">Analytics dashboard</h1>
      </header>

      <div className="mb-6 grid grid-cols-2 gap-4 sm:grid-cols-4">
        <Stat label="Avg rating" value={d.average_rating ?? "—"} />
        <Stat label="Recommendation CTR" value={`${((d.recommendation_ctr ?? 0) * 100).toFixed(1)}%`} />
        <Stat label="Cuisines" value={cuisines.length} />
        <Stat label="Review labels" value={sentiment.length} />
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <Card title="Top cuisines">
          <ResponsiveContainer width="100%" height={280}>
            <BarChart data={cuisines} layout="vertical" margin={{ left: 20 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#eadfce" />
              <XAxis type="number" tick={{ fontSize: 12 }} />
              <YAxis type="category" dataKey="cuisine" width={90} tick={{ fontSize: 12 }} />
              <Tooltip />
              <Bar dataKey="count" fill="#e8a13a" radius={[0, 4, 4, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </Card>

        <Card title="Sentiment distribution">
          <ResponsiveContainer width="100%" height={280}>
            <PieChart>
              <Pie data={sentiment} dataKey="value" nameKey="name" outerRadius={100} label>
                {sentiment.map((_, i) => (
                  <Cell key={i} fill={COLORS[i % COLORS.length]} />
                ))}
              </Pie>
              <Tooltip />
            </PieChart>
          </ResponsiveContainer>
        </Card>

        <Card title="Interaction types">
          <ResponsiveContainer width="100%" height={280}>
            <BarChart data={interactions}>
              <CartesianGrid strokeDasharray="3 3" stroke="#eadfce" />
              <XAxis dataKey="name" tick={{ fontSize: 12 }} />
              <YAxis tick={{ fontSize: 12 }} />
              <Tooltip />
              <Bar dataKey="value" fill="#3d1f2e" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </Card>

        <Card title="Top rated restaurants">
          <ul className="divide-y divide-cream">
            {restaurants.map((r, i) => (
              <li key={i} className="flex items-center justify-between py-2 text-sm">
                <span className="text-aubergine">{r.name}</span>
                <span className="font-semibold text-saffron-dark">★ {r.rating?.toFixed(1)}</span>
              </li>
            ))}
          </ul>
        </Card>
      </div>
    </div>
  );
}
