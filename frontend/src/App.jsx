import React, { useEffect, useState } from "react";
import api from "./api";

export default function App() {
  const [token, setToken] = useState(localStorage.getItem("access"));
  const [mode, setMode] = useState("login");
  const [form, setForm] = useState({ username: "", password: "", email: "", first_name: "", last_name: "" });
  const [data, setData] = useState({ jobs: [], applications: [], dashboard: null, profile: null });
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);

  const update = (e) => setForm({ ...form, [e.target.name]: e.target.value });
  const loadData = async () => {
    try {
      const [jobs, applications, dashboard, profile] = await Promise.all([
        api.get("jobs/"), api.get("applications/"), api.get("dashboard/"), api.get("profile/")
      ]);
      setData({ jobs: jobs.data, applications: applications.data, dashboard: dashboard.data, profile: profile.data });
    } catch (err) { setMessage(err.response?.data?.detail || "Could not load portal data."); }
  };
  useEffect(() => { if (token) loadData(); }, [token]);

  const submitAuth = async (e) => {
    e.preventDefault(); setBusy(true); setMessage("");
    try {
      if (mode === "register") {
        await api.post("auth/register/", form);
        setMessage("Registration successful. Please log in.");
        setMode("login");
      } else {
        const res = await api.post("auth/token/", { username: form.username, password: form.password });
        localStorage.setItem("access", res.data.access);
        localStorage.setItem("refresh", res.data.refresh);
        setToken(res.data.access);
      }
    } catch (err) {
      const d = err.response?.data;
      setMessage(d ? Object.entries(d).map(([k,v]) => `${k}: ${Array.isArray(v) ? v.join(", ") : v}`).join(" | ") : "Request failed.");
    } finally { setBusy(false); }
  };

  const apply = async (jobId) => {
    try { await api.post("applications/", { job: jobId }); setMessage("Application submitted successfully."); loadData(); }
    catch (err) { setMessage(err.response?.data?.detail || "Unable to apply."); }
  };
  const saveProfile = async (e) => {
    e.preventDefault();
    const body = new FormData();
    ["phone","department","graduation_year","cgpa","skills"].forEach(k => body.append(k, data.profile?.[k] ?? ""));
    if (e.target.resume.files[0]) body.append("resume", e.target.resume.files[0]);
    try { const res = await api.patch("profile/", body); setData({...data, profile:res.data}); setMessage("Profile updated."); }
    catch { setMessage("Profile update failed. Check the entered values."); }
  };
  const logout = () => { localStorage.clear(); setToken(null); setData({jobs:[],applications:[],dashboard:null,profile:null}); };

  if (!token) return <main className="auth-wrap"><form className="auth card" onSubmit={submitAuth}>
    <div className="brand">PLACEMENT<span>PORTAL</span></div><h1>{mode === "login" ? "Welcome back" : "Create student account"}</h1>
    <p className="muted">Automated Placement Cell Management System</p>
    {mode === "register" && <>
      <input name="first_name" placeholder="First name" value={form.first_name} onChange={update} required />
      <input name="last_name" placeholder="Last name" value={form.last_name} onChange={update} />
      <input name="email" type="email" placeholder="Email address" value={form.email} onChange={update} required />
    </>}
    <input name="username" placeholder="Username" value={form.username} onChange={update} required />
    <input name="password" type="password" placeholder="Password (minimum 8 characters)" value={form.password} onChange={update} required />
    <button disabled={busy}>{busy ? "Please wait..." : mode === "login" ? "Log in" : "Register"}</button>
    <p className="switch" onClick={() => setMode(mode === "login" ? "register" : "login")}>{mode === "login" ? "New student? Create an account" : "Already registered? Log in"}</p>
    {message && <p className="notice">{message}</p>}
  </form></main>;

  return <div className="app-shell">
    <aside className="sidebar"><div className="brand">PLACEMENT<span>PORTAL</span></div><p className="nav-active">▦ Overview</p><p>▤ Opportunities</p><p>◷ My applications</p><p>♙ My profile</p><div className="side-bottom"><button className="secondary" onClick={logout}>Log out</button></div></aside>
    <main className="content">
      <header><div><p className="eyebrow">STUDENT WORKSPACE</p><h1>Dashboard</h1><p className="muted">Track opportunities and manage your placement journey.</p></div><div className="avatar">{data.profile?.username?.[0]?.toUpperCase() || "S"}</div></header>
      {message && <div className="notice">{message}<button className="close" onClick={()=>setMessage("")}>×</button></div>}
      <section className="stats">
        <div className="stat card"><span>Available jobs</span><strong>{data.dashboard?.available_jobs ?? 0}</strong></div>
        <div className="stat card"><span>My applications</span><strong>{data.dashboard?.my_applications ?? 0}</strong></div>
        <div className="stat card"><span>My department</span><strong className="small-value">{data.profile?.department || "Not set"}</strong></div>
      </section>
      <section className="panel card"><div className="section-head"><div><h2>My profile</h2><p className="muted">Keep your details updated for eligibility checks.</p></div></div>
        <form className="profile-form" onSubmit={saveProfile}>
          <label>Phone<input value={data.profile?.phone || ""} onChange={e=>setData({...data,profile:{...data.profile,phone:e.target.value}})} /></label>
          <label>Department<input value={data.profile?.department || ""} onChange={e=>setData({...data,profile:{...data.profile,department:e.target.value}})} placeholder="e.g. CSE" /></label>
          <label>Graduation year<input type="number" value={data.profile?.graduation_year || ""} onChange={e=>setData({...data,profile:{...data.profile,graduation_year:e.target.value}})} /></label>
          <label>CGPA<input type="number" step="0.01" value={data.profile?.cgpa || ""} onChange={e=>setData({...data,profile:{...data.profile,cgpa:e.target.value}})} /></label>
          <label className="wide">Skills<input value={data.profile?.skills || ""} onChange={e=>setData({...data,profile:{...data.profile,skills:e.target.value}})} placeholder="Python, Java, SQL..." /></label>
          <label className="wide">Resume (PDF)<input type="file" name="resume" accept=".pdf,.doc,.docx" /></label>
          <button className="wide">Save profile</button>
        </form>
      </section>
      <section className="panel card"><div className="section-head"><div><h2>Latest opportunities</h2><p className="muted">Explore jobs posted by the placement team.</p></div><span className="pill">{data.jobs.length} openings</span></div>
        <div className="job-list">{data.jobs.map(job=><article className="job" key={job.id}>
          <div className="company-mark">{job.company_name?.[0] || "C"}</div><div className="job-info"><h3>{job.title}</h3><p>{job.company_name} · Deadline: {job.deadline}</p><small>Minimum CGPA: {job.eligibility_cgpa} {job.package_lpa ? `· ${job.package_lpa} LPA` : ""}</small></div>
          <button onClick={()=>apply(job.id)}>Apply</button>
        </article>)}
        {!data.jobs.length && <p className="empty">No active opportunities yet. Please check again later.</p>}</div>
      </section>
      <section className="panel card"><h2>My applications</h2><div className="table-wrap"><table><thead><tr><th>Role</th><th>Company</th><th>Applied on</th><th>Status</th></tr></thead><tbody>
        {data.applications.map(a=><tr key={a.id}><td>{a.job_title}</td><td>{a.company_name}</td><td>{new Date(a.applied_at).toLocaleDateString()}</td><td><span className="status">{a.status}</span></td></tr>)}
      </tbody></table>{!data.applications.length && <p className="empty">You have not applied to any jobs yet.</p>}</div></section>
      <footer>Automated Placement Cell Management System · Built with Django, React and MySQL</footer>
    </main>
  </div>;
}
