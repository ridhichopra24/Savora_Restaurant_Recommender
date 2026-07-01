import { useState } from "react";
import { api } from "../services/api.js";
import { useAuth } from "../hooks/useAuth.jsx";
import { useGeolocation } from "../hooks/useGeolocation.js";
import { useRecommendations } from "../hooks/useRecommendations.js";
import RecommendationSection from "../components/RecommendationSection.jsx";
import ModeBar from "../components/ModeBar.jsx";

export default function Recommendations() {
  const { user } = useAuth();
  const { coords, status, request, usingFallback } = useGeolocation();
  const userId = user?.id;
  const [mode, setMode] = useState("balanced");

  const forYou = useRecommendations(
    () => (userId ? api.hybrid(userId, mode) : Promise.resolve([])),
    [userId, mode]
  );
  const nearby = useRecommendations(
    () => (userId ? api.location(userId, coords.lat, coords.lon, 8) : Promise.resolve([])),
    [userId, coords.lat, coords.lon]
  );
  const collaborative = useRecommendations(
    () => (userId ? api.collaborative(userId) : Promise.resolve([])),
    [userId]
  );

  const modeLabels = {
    balanced: "a balanced mix of all signals",
    nearby: "restaurants closest to you",
    foodie: "cuisine matches and rave reviews",
    top_rated: "the highest-rated spots",
    budget: "places that fit your budget",
    trending: "what's popular right now",
  };

  return (
    <div className="mx-auto max-w-7xl px-4 py-8">
      <header className="mb-4 flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="text-xs font-semibold uppercase tracking-widest text-saffron-dark">
            {user ? `Hi ${user.username}` : "Personalized"}
          </p>
          <h1 className="text-3xl font-bold text-aubergine">Discover great food near you</h1>
          <p className="mt-1 text-sm text-aubergine/60">
            {status === "granted"
              ? "Using your current location."
              : usingFallback
              ? "Showing Bangalore by default — enable location for nearby spots."
              : "Detecting your location..."}
          </p>
        </div>
        {usingFallback && (
          <button
            onClick={request}
            className="rounded-lg bg-aubergine px-3 py-1.5 text-sm font-medium text-cream transition hover:bg-aubergine-light"
          >
            Enable location
          </button>
        )}
      </header>

      <ModeBar active={mode} onChange={setMode} />

      <RecommendationSection
        title="Recommended for you"
        subtitle={`Showing ${modeLabels[mode]}`}
        state={forYou}
        userId={userId}
      />
      <RecommendationSection
        title="Nearby restaurants"
        subtitle="Great matches close to you right now"
        state={nearby}
        userId={userId}
      />
      <RecommendationSection
        title="Diners like you also loved"
        subtitle="From people whose tastes resemble yours"
        state={collaborative}
        userId={userId}
      />
    </div>
  );
}
