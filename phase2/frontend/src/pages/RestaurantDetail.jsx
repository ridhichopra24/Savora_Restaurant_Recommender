import { useState } from "react";
import { useParams, Link } from "react-router-dom";
import { api } from "../services/api.js";
import { useRecommendations } from "../hooks/useRecommendations.js";
import RecommendationCard from "../components/RecommendationCard.jsx";
import { Loading, ErrorBox } from "../components/States.jsx";

const FALLBACK = "https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?w=1200";

const ASPECTS = [
  ["food_sentiment", "Food"],
  ["service_sentiment", "Service"],
  ["ambience_sentiment", "Ambience"],
  ["pricing_sentiment", "Pricing"],
];

function SentimentBar({ label, value }) {
  // value is -1..1; map to 0..100% width and color
  const pct = value == null ? 50 : Math.round(((value + 1) / 2) * 100);
  const color = value == null ? "#cbb89e" : value >= 0.05 ? "#4f9d69" : value <= -0.05 ? "#c2533f" : "#e8a13a";
  return (
    <div>
      <div className="mb-1 flex justify-between text-xs text-aubergine/70">
        <span>{label}</span>
        <span>{value == null ? "no data" : value.toFixed(2)}</span>
      </div>
      <div className="h-2 w-full overflow-hidden rounded-full bg-cream">
        <div className="h-full rounded-full transition-all" style={{ width: `${pct}%`, backgroundColor: color }} />
      </div>
    </div>
  );
}

export default function RestaurantDetail() {
  const { id } = useParams();
  const restaurantId = Number(id);
  const [userId] = useState(1);

  const sentiment = useRecommendations(() => api.sentiment(restaurantId), [restaurantId]);
  const similar = useRecommendations(() => api.content(restaurantId), [restaurantId]);
  const s = sentiment.data[0];

  return (
    <div className="mx-auto max-w-5xl px-4 py-6">
      <Link to="/" className="mb-4 inline-flex items-center gap-1 text-sm font-medium text-saffron-dark hover:underline">
        ‹ Back to recommendations
      </Link>

      <div className="overflow-hidden rounded-2xl bg-white shadow-sm ring-1 ring-black/5">
        <div className="h-60 overflow-hidden bg-cream sm:h-72">
          <img src={FALLBACK} alt="Restaurant" className="h-full w-full object-cover" />
        </div>
        <div className="p-6">
          <h1 className="text-2xl font-bold text-aubergine">Restaurant #{restaurantId}</h1>

          <div className="mt-6 grid grid-cols-1 gap-6 sm:grid-cols-2">
            <div>
              <h2 className="mb-3 text-sm font-semibold uppercase tracking-wide text-aubergine/70">
                Sentiment breakdown
              </h2>
              {sentiment.loading && <Loading label="Analyzing reviews..." />}
              {sentiment.error && <ErrorBox message={sentiment.error} onRetry={sentiment.reload} />}
              {s && (
                <div className="space-y-3">
                  <SentimentBar label="Overall" value={s.average_sentiment} />
                  {ASPECTS.map(([key, label]) => (
                    <SentimentBar key={key} label={label} value={s[key]} />
                  ))}
                </div>
              )}
            </div>

            <div className="rounded-xl bg-cream/60 p-4">
              <h2 className="mb-2 text-sm font-semibold uppercase tracking-wide text-aubergine/70">
                Why you might like it
              </h2>
              <p className="text-sm text-aubergine/75">
                Recommendation reasons appear on each card. Open this restaurant from a
                recommendation list to see your personalized explanation, or browse the
                similar spots below.
              </p>
            </div>
          </div>
        </div>
      </div>

      <section className="mt-10">
        <h2 className="mb-4 text-xl font-bold text-aubergine">Similar restaurants</h2>
        {similar.loading && <Loading />}
        {similar.error && <ErrorBox message={similar.error} onRetry={similar.reload} />}
        {!similar.loading && !similar.error && (
          <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-3">
            {similar.data.map((rec, i) => (
              <RecommendationCard key={rec.restaurant?.id ?? i} rec={rec} userId={userId} />
            ))}
          </div>
        )}
      </section>
    </div>
  );
}
