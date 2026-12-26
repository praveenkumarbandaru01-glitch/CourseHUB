import { useState } from "react";
import { Link, Navigate, Route, Routes } from "react-router-dom";
import api from "./api";
import { AdminDashboard, StudentDashboard, TrainerDashboard } from "./Dashboards";
import { useAuth } from "./AuthContext";
import { CourseDetail, Courses, Home, TrainerProfile, Trainers } from "./pages";

function AuthForm({ register }) {
  const { user, login } = useAuth();
  const [form, setForm] = useState({ full_name: "", email: "", password: "" });
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  if (user) return <Navigate to={`/${user.role}-dashboard`} replace />;

  async function submit(event) {
    event.preventDefault();
    setBusy(true);
    setError("");
    try {
      if (register) await api.post("/auth/register/", form);
      await login(form.email, form.password);
    } catch (err) {
      const data = err.response?.data;
      setError(data ? Object.values(data).flat().join(" ") : "Cannot reach the server.");
    } finally {
      setBusy(false);
    }
  }

  const field = (name, label, type) => (
    <label className="d-block mb-3">
      {label}
      <input className="form-control" type={type} required value={form[name]}
        onChange={(e) => setForm({ ...form, [name]: e.target.value })} />
    </label>
  );

  return (
    <form className="mx-auto" style={{ maxWidth: 400 }} onSubmit={submit}>
      <h1 className="h3 mb-3">{register ? "Create student account" : "Log in"}</h1>
      {error && <div className="alert alert-danger">{error}</div>}
      {register && field("full_name", "Full name", "text")}
      {field("email", "Email", "email")}
      {field("password", "Password", "password")}
      <button className="btn btn-primary w-100" disabled={busy}>
        {register ? "Create account" : "Log in"}
      </button>
      <p className="mt-3">
        <Link to={register ? "/login" : "/register"}>
          {register ? "I already have an account" : "Register as a student"}
        </Link>
      </p>
    </form>
  );
}

function Dashboard({ role }) {
  const { user, loading, logout } = useAuth();
  if (loading) return <p>Loading...</p>;
  if (!user) return <Navigate to="/login" replace />;
  if (user.role !== role) return <p>You do not have access to this page.</p>;
  return (
    <>
      <h1 className="h3">Welcome, {user.full_name}</h1>
      <button className="btn btn-outline-primary mb-4" onClick={logout}>Log out</button>
      {role === "admin" && <AdminDashboard />}
      {role === "student" && <StudentDashboard />}
      {role === "trainer" && <TrainerDashboard />}
    </>
  );
}

export default function App() {
  return (
    <>
      <nav className="navbar navbar-dark" style={{ background: "#0b2a5b" }}>
        <div className="container justify-content-start gap-3">
          <Link className="navbar-brand" to="/">CourseHUB</Link>
          <Link className="nav-link text-white" to="/courses">Courses</Link>
          <Link className="nav-link text-white" to="/trainers">Trainers</Link>
          <Link className="nav-link text-white ms-auto" to="/login">My account</Link>
        </div>
      </nav>
      <main className="container py-4">
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/courses" element={<Courses />} />
          <Route path="/courses/:id" element={<CourseDetail />} />
          <Route path="/trainers" element={<Trainers />} />
          <Route path="/trainers/:id" element={<TrainerProfile />} />
          <Route path="/login" element={<AuthForm key="login" />} />
          <Route path="/register" element={<AuthForm key="register" register />} />
          {["admin", "student", "trainer"].map((role) => (
            <Route key={role} path={`/${role}-dashboard`} element={<Dashboard role={role} />} />
          ))}
          <Route path="*" element={<p>Page not found.</p>} />
        </Routes>
      </main>
    </>
  );
}
