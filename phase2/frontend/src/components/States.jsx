export function Loading({ label = "Finding restaurants for you..." }) {
  return (
    <div className="flex flex-col items-center justify-center py-16 text-aubergine/60">
      <div className="h-9 w-9 animate-spin rounded-full border-4 border-cream border-t-saffron" />
      <p className="mt-3 text-sm">{label}</p>
    </div>
  );
}

export function ErrorBox({ message, onRetry }) {
  return (
    <div className="flex flex-col items-center justify-center rounded-xl bg-white py-12 text-center ring-1 ring-black/5">
      <p className="font-semibold text-aubergine">Couldn't load recommendations</p>
      <p className="mt-1 max-w-md text-sm text-aubergine/60">{message}</p>
      {onRetry && (
        <button
          onClick={onRetry}
          className="mt-4 rounded-lg bg-saffron px-4 py-2 text-sm font-medium text-aubergine transition hover:bg-saffron-dark"
        >
          Try again
        </button>
      )}
    </div>
  );
}

export function Empty({ label = "No recommendations yet." }) {
  return (
    <div className="rounded-xl bg-white py-12 text-center text-aubergine/60 ring-1 ring-black/5">
      {label}
    </div>
  );
}
