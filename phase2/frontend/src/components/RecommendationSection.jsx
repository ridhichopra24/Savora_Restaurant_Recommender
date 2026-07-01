import RecommendationCard from "./RecommendationCard.jsx";
import { Loading, ErrorBox, Empty } from "./States.jsx";

export default function RecommendationSection({ title, subtitle, state, userId }) {
  const { data, loading, error, reload } = state;
  return (
    <section className="mb-12">
      <div className="mb-4">
        <h2 className="text-xl font-bold text-aubergine">{title}</h2>
        {subtitle && <p className="text-sm text-aubergine/60">{subtitle}</p>}
      </div>
      {loading && <Loading />}
      {!loading && error && <ErrorBox message={error} onRetry={reload} />}
      {!loading && !error && data.length === 0 && <Empty />}
      {!loading && !error && data.length > 0 && (
        <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
          {data.map((rec, i) => (
            <RecommendationCard key={rec.restaurant?.id ?? i} rec={rec} userId={userId} />
          ))}
        </div>
      )}
    </section>
  );
}
