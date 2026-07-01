import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { api } from "../services/api.js";
import { useAuth } from "../hooks/useAuth.jsx";
import { useGeolocation } from "../hooks/useGeolocation.js";

const CUISINES = [
  "North Indian", "South Indian", "Chinese", "Italian", "Cafe", "Fast Food",
  "Biryani", "Mughlai", "Street Food", "Continental", "Bengali", "Desserts",
];
const PRICES = [["₹", "Budget"], ["₹₹", "Moderate"], ["₹₹₹", "Premium"], ["₹₹₹₹", "Fine dining"]];
const DIETS = ["veg", "non-veg", "eggetarian", "vegan"];
const SPICE = ["mild", "medium", "spicy"];

function Chip({ active, onClick, children }) {
  return (
    <button
      type="button"
      onClick={onClick}
      className={`rounded-full border px-4 py-2 text-sm font-medium transition ${
        active
          ? "border-saffron bg-saffron text-aubergine"
          : "border-aubergine/20 bg-white text-aubergine/70 hover:border-saffron"
      }`}
    >
      {children}
    </button>
  );
}

export default function Onboarding() {
  const { refreshUser } = useAuth();
  const { coords } = useGeolocation();
  const navigate = useNavigate();
  const [step, setStep] = useState(0);
  const [cuisines, setCuisines] = useState([]);
  const [price, setPrice] = useState("₹₹");
  const [diet, setDiet] = useState("non-veg");
  const [spice, setSpice] = useState("medium");
  const [busy, setBusy] = useState(false);

  const toggle = (c) =>
    setCuisines((prev) => (prev.includes(c) ? prev.filter((x) => x !== c) : [...prev, c]));

  const finish = async () => {
    setBusy(true);
    try {
      await api.onboarding({
        preferred_cuisines: cuisines,
        preferred_price_range: price,
        dietary_preference: diet,
        spice_preference: spice,
        favorite_dishes: [],
        latitude: coords.lat,
        longitude: coords.lon,
      });
      await refreshUser();
      navigate("/");
    } finally {
      setBusy(false);
    }
  };

  const steps = [
    {
      title: "What cuisines do you love?",
      subtitle: "Pick a few — this helps us recommend from day one.",
      body: (
        <div className="flex flex-wrap gap-2">
          {CUISINES.map((c) => (
            <Chip key={c} active={cuisines.includes(c)} onClick={() => toggle(c)}>{c}</Chip>
          ))}
        </div>
      ),
      canNext: cuisines.length > 0,
    },
    {
      title: "What's your usual budget?",
      subtitle: "We'll prioritize places that fit.",
      body: (
        <div className="flex flex-wrap gap-2">
          {PRICES.map(([val, label]) => (
            <Chip key={val} active={price === val} onClick={() => setPrice(val)}>
              {val} · {label}
            </Chip>
          ))}
        </div>
      ),
      canNext: true,
    },
    {
      title: "Any dietary preference?",
      subtitle: "",
      body: (
        <div className="space-y-4">
          <div className="flex flex-wrap gap-2">
            {DIETS.map((d) => (
              <Chip key={d} active={diet === d} onClick={() => setDiet(d)}>{d}</Chip>
            ))}
          </div>
          <div>
            <p className="mb-2 text-sm font-medium text-aubergine/70">Spice level</p>
            <div className="flex flex-wrap gap-2">
              {SPICE.map((s) => (
                <Chip key={s} active={spice === s} onClick={() => setSpice(s)}>{s}</Chip>
              ))}
            </div>
          </div>
        </div>
      ),
      canNext: true,
    },
  ];

  const cur = steps[step];

  return (
    <div className="mx-auto max-w-2xl px-4 py-10">
      <div className="mb-6 flex gap-2">
        {steps.map((_, i) => (
          <div key={i} className={`h-1.5 flex-1 rounded-full ${i <= step ? "bg-saffron" : "bg-aubergine/15"}`} />
        ))}
      </div>

      <div className="rounded-2xl bg-white p-8 shadow-sm ring-1 ring-black/5">
        <h1 className="text-2xl font-bold text-aubergine">{cur.title}</h1>
        {cur.subtitle && <p className="mt-1 text-sm text-aubergine/60">{cur.subtitle}</p>}
        <div className="mt-6">{cur.body}</div>

        <div className="mt-8 flex justify-between">
          <button
            onClick={() => setStep((s) => Math.max(0, s - 1))}
            disabled={step === 0}
            className="rounded-lg px-4 py-2 text-sm font-medium text-aubergine/60 disabled:opacity-0"
          >
            Back
          </button>
          {step < steps.length - 1 ? (
            <button
              onClick={() => setStep((s) => s + 1)}
              disabled={!cur.canNext}
              className="rounded-lg bg-aubergine px-6 py-2 text-sm font-semibold text-cream transition hover:bg-aubergine-light disabled:opacity-50"
            >
              Continue
            </button>
          ) : (
            <button
              onClick={finish}
              disabled={busy}
              className="rounded-lg bg-saffron px-6 py-2 text-sm font-semibold text-aubergine transition hover:bg-saffron-dark disabled:opacity-60"
            >
              {busy ? "Saving..." : "Start exploring"}
            </button>
          )}
        </div>
      </div>
    </div>
  );
}
