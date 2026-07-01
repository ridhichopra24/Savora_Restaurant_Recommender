import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../hooks/useAuth.jsx";

export default function Signup() {
  const { signup } = useAuth();
  const navigate = useNavigate();
  const [form, setForm] = useState({ username: "", email: "", password: "" });
  const [error, setError] = useState(null);
  const [busy, setBusy] = useState(false);

  const update = (k) => (e) => setForm({ ...form, [k]: e.target.value });

  const submit = async (e) => {
    e.preventDefault();
    setError(null);
    setBusy(true);
    try {
      await signup(form);
      navigate("/onboarding");
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="flex min-h-[80vh] items-center justify-center px-4">
      <div className="w-full max-w-md rounded-2xl bg-white p-8 shadow-sm ring-1 ring-black/5">
        <h1 className="text-2xl font-bold text-aubergine">Create your account</h1>
        <p className="mt-1 text-sm text-aubergine/60">Tell us what you love, and we'll do the rest.</p>

        <form onSubmit={submit} className="mt-6 space-y-4">
          <div>
            <label className="text-sm font-medium text-aubergine/80">Username</label>
            <input
              required minLength={3} value={form.username} onChange={update("username")}
              className="mt-1 w-full rounded-lg border border-aubergine/20 px-3 py-2 focus:border-saffron focus:outline-none focus:ring-1 focus:ring-saffron"
            />
          </div>
          <div>
            <label className="text-sm font-medium text-aubergine/80">Email</label>
            <input
              type="email" required value={form.email} onChange={update("email")}
              className="mt-1 w-full rounded-lg border border-aubergine/20 px-3 py-2 focus:border-saffron focus:outline-none focus:ring-1 focus:ring-saffron"
            />
          </div>
          <div>
            <label className="text-sm font-medium text-aubergine/80">Password</label>
            <input
              type="password" required minLength={6} value={form.password} onChange={update("password")}
              className="mt-1 w-full rounded-lg border border-aubergine/20 px-3 py-2 focus:border-saffron focus:outline-none focus:ring-1 focus:ring-saffron"
            />
            <p className="mt-1 text-xs text-aubergine/50">At least 6 characters.</p>
          </div>
          {error && <p className="text-sm text-red-600">{error}</p>}
          <button
            type="submit" disabled={busy}
            className="w-full rounded-lg bg-saffron py-2.5 font-semibold text-aubergine transition hover:bg-saffron-dark disabled:opacity-60"
          >
            {busy ? "Creating account..." : "Sign up"}
          </button>
        </form>

        <p className="mt-5 text-center text-sm text-aubergine/60">
          Already have an account?{" "}
          <Link to="/login" className="font-semibold text-saffron-dark hover:underline">
            Log in
          </Link>
        </p>
      </div>
    </div>
  );
}
