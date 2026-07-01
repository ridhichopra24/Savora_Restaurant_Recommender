import { Routes, Route, Link, Navigate, useLocation } from "react-router-dom";
import { useAuth } from "./hooks/useAuth.jsx";
import Recommendations from "./pages/Recommendations.jsx";
import Dashboard from "./pages/Dashboard.jsx";
import RestaurantDetail from "./pages/RestaurantDetail.jsx";
import Login from "./pages/Login.jsx";
import Signup from "./pages/Signup.jsx";
import Onboarding from "./pages/Onboarding.jsx";

function NavLink({ to, children }) {
  const { pathname } = useLocation();
  const active = pathname === to;
  return (
    <Link
      to={to}
      className={`rounded-lg px-3 py-1.5 text-sm font-medium transition ${
        active ? "bg-saffron text-aubergine" : "text-cream/80 hover:text-cream"
      }`}
    >
      {children}
    </Link>
  );
}

function Protected({ children }) {
  const { user, loading } = useAuth();
  if (loading) {
    return (
      <div className="flex min-h-[60vh] items-center justify-center">
        <div className="h-9 w-9 animate-spin rounded-full border-4 border-cream border-t-saffron" />
      </div>
    );
  }
  if (!user) return <Navigate to="/login" replace />;
  // Force onboarding if not completed
  if (!user.onboarded) return <Navigate to="/onboarding" replace />;
  return children;
}

function Nav() {
  const { user, logout } = useAuth();
  return (
    <nav className="sticky top-0 z-10 bg-aubergine">
      <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-3">
        <Link to="/" className="flex items-center gap-2 text-lg font-bold text-cream">
          <span className="text-saffron">◍</span> Savora
        </Link>
        <div className="flex items-center gap-1">
          {user ? (
            <>
              <NavLink to="/">Discover</NavLink>
              <NavLink to="/dashboard">Dashboard</NavLink>
              <span className="ml-2 text-sm text-cream/60">{user.username}</span>
              <button
                onClick={logout}
                className="ml-2 rounded-lg px-3 py-1.5 text-sm font-medium text-cream/80 hover:text-cream"
              >
                Log out
              </button>
            </>
          ) : (
            <>
              <NavLink to="/login">Log in</NavLink>
              <NavLink to="/signup">Sign up</NavLink>
            </>
          )}
        </div>
      </div>
    </nav>
  );
}

export default function App() {
  return (
    <div className="min-h-screen bg-cream">
      <Nav />
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route path="/signup" element={<Signup />} />
        <Route path="/onboarding" element={<Onboarding />} />
        <Route path="/" element={<Protected><Recommendations /></Protected>} />
        <Route path="/dashboard" element={<Protected><Dashboard /></Protected>} />
        <Route path="/restaurant/:id" element={<Protected><RestaurantDetail /></Protected>} />
      </Routes>
    </div>
  );
}
