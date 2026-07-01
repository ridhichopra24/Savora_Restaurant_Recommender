const MODE_META = {
  balanced: { label: "Balanced", icon: "⚖️", hint: "A bit of everything" },
  nearby: { label: "Nearby", icon: "📍", hint: "Closest to you" },
  foodie: { label: "Foodie", icon: "🍽️", hint: "Cuisine & reviews" },
  top_rated: { label: "Top Rated", icon: "⭐", hint: "Highest rated" },
  budget: { label: "Budget", icon: "💸", hint: "Fits your budget" },
  trending: { label: "Trending", icon: "🔥", hint: "Popular now" },
};

const ORDER = ["balanced", "nearby", "foodie", "top_rated", "budget", "trending"];

export default function ModeBar({ active, onChange }) {
  return (
    <div className="sticky top-[57px] z-[5] -mx-4 mb-6 border-b border-aubergine/10 bg-cream/95 px-4 py-3 backdrop-blur">
      <div className="flex gap-2 overflow-x-auto pb-1">
        {ORDER.map((id) => {
          const m = MODE_META[id];
          const isActive = active === id;
          return (
            <button
              key={id}
              onClick={() => onChange(id)}
              title={m.hint}
              className={`flex shrink-0 items-center gap-1.5 rounded-full border px-4 py-2 text-sm font-medium transition ${
                isActive
                  ? "border-saffron bg-saffron text-aubergine shadow-sm"
                  : "border-aubergine/15 bg-white text-aubergine/70 hover:border-saffron/60"
              }`}
            >
              <span>{m.icon}</span>
              {m.label}
            </button>
          );
        })}
      </div>
    </div>
  );
}
