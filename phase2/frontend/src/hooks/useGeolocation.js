import { useCallback, useEffect, useState } from "react";

const BANGALORE = { lat: 12.9716, lon: 77.5946 }; // sensible default

export function useGeolocation() {
  const [coords, setCoords] = useState(null);
  const [status, setStatus] = useState("idle"); // idle | prompting | granted | denied | unsupported

  const request = useCallback(() => {
    if (!navigator.geolocation) {
      setStatus("unsupported");
      setCoords(BANGALORE);
      return;
    }
    setStatus("prompting");
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        setCoords({ lat: pos.coords.latitude, lon: pos.coords.longitude });
        setStatus("granted");
      },
      () => {
        setStatus("denied");
        setCoords(BANGALORE); // fall back so the app still works
      },
      { enableHighAccuracy: true, timeout: 8000 }
    );
  }, []);

  // Auto-request once on mount
  useEffect(() => {
    request();
  }, [request]);

  return { coords: coords || BANGALORE, status, request, usingFallback: status === "denied" || status === "unsupported" };
}
