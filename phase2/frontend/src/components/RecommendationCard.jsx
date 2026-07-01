import { Link } from "react-router-dom";
import { api } from "../services/api.js";

function ScoreRing({ score }) {
  const pct = Math.round((score ?? 0) * 100);
  return (
    <div className="relative flex h-12 w-12 shrink-0 items-center justify-center">
      <svg className="h-12 w-12 -rotate-90" viewBox="0 0 36 36">
        <circle cx="18" cy="18" r="15.5" fill="none" stroke="#eadfce" strokeWidth="3" />
        <circle
          cx="18" cy="18" r="15.5" fill="none" stroke="#e8a13a" strokeWidth="3"
          strokeDasharray={`${pct} 100`} strokeLinecap="round"
        />
      </svg>
      <span className="absolute text-[10px] font-bold text-aubergine">{pct}</span>
    </div>
  );
}

export default function RecommendationCard({ rec, userId }) {
  const r = rec.restaurant;
  const score = rec.final_score ?? rec.collaborative_score ?? rec.similarity_score;
  const reasons = rec.reasons || [];

  // Prefer the thumbnail; fall back to cover, then to the cuisine-labeled fallback.
  const img = r.images?.thumbnail || r.images?.cover || r.image_url;
  const fallback = r.images?.fallback ||
    `https://placehold.co/400x300/555555/ffffff/png?text=${encodeURIComponent(r.cuisine || "Food")}`;

  const handleClick = () => {
    if (userId) api.interact(userId, r.id, "click").catch(() => {});
  };

  return (
    <Link
      to={`/restaurant/${r.id}`}
      onClick={handleClick}
      className="group flex flex-col overflow-hidden rounded-2xl bg-white shadow-sm ring-1 ring-black/5 transition hover:-translate-y-1 hover:shadow-xl"
    >
      <div className="relative h-40 overflow-hidden bg-cream">
        <img
          src={img || fallback}
          alt={r.name}
          loading="lazy"
          onError={(e) => { if (e.currentTarget.src !== fallback) e.currentTarget.src = fallback; }}
          className="h-full w-full object-cover transition duration-500 group-hover:scale-105"
        />
        <span className="absolute left-3 top-3 rounded-full bg-aubergine/90 px-2.5 py-1 text-xs font-medium text-cream">
          {r.cuisine}
        </span>
        {r.is_vegetarian === 1 && (
          <span className="absolute right-3 top-3 rounded bg-green-600 px-1.5 py-0.5 text-[10px] font-bold text-white">
            VEG
          </span>
        )}
      </div>

      <div className="flex flex-1 flex-col gap-2 p-4">
        <div className="flex items-start justify-between gap-3">
          <div>
            <h3 className="font-semibold leading-tight text-aubergine">{r.name}</h3>
            <p className="mt-0.5 text-xs text-aubergine/60">
              {r.locality ? `${r.locality}, ` : ""}{r.city} · {r.price_range}
              {rec.distance_km != null && ` · ${rec.distance_km} km away`}
            </p>
          </div>
          {score != null && <ScoreRing score={score} />}
        </div>

        <div className="flex items-center gap-1 text-sm">
          <span className="font-semibold text-saffron-dark">★ {r.rating?.toFixed(1)}</span>
          {r.popular_dishes?.length > 0 && (
            <span className="truncate text-xs text-aubergine/50">· {r.popular_dishes[0]}</span>
          )}
        </div>

        {reasons.length > 0 && (
          <ul className="mt-1 space-y-1 border-t border-cream pt-2">
            {reasons.slice(0, 2).map((reason, i) => (
              <li key={i} className="flex gap-1.5 text-xs text-aubergine/75">
                <span className="text-saffron">›</span>
                {reason}
              </li>
            ))}
          </ul>
        )}
      </div>
    </Link>
  );
}
