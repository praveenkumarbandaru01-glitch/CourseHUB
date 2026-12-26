import { useState } from "react";
import { Link } from "react-router-dom";
import api from "./api";
import useApi from "./useApi";

function Enrollments({ title, empty, filter, actions = [], onChange }) {
  const [page, setPage] = useState(1);
  const [version, setVersion] = useState(0);
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);
  const { data, error } = useApi("/enrollments/", { ...filter, page, version });

  async function act(id, action) {
    if (action !== "approve" && !window.confirm(`Are you sure you want to ${action} this application?`)) return;
    setBusy(true);
    setMessage("");
    try {
      await api.post(`/enrollments/${id}/${action}/`);
      setPage(1);
      setVersion((v) => v + 1);
      onChange?.();
    } catch (err) {
      setMessage(Object.values(err.response?.data ?? { detail: "Could not save. Try again." }).flat().join(" "));
    } finally {
      setBusy(false);
    }
  }

  return (
    <section className="mb-4">
      <h2 className="h5">{title}</h2>
      {message && <div className="alert alert-danger">{message}</div>}
      {!data ? <p>{error || "Loading..."}</p> : data.count === 0 ? <p>{empty}</p> : (
        <div className="table-responsive">
          <table className="table align-middle">
            <thead><tr><th>Student</th><th>Course</th><th>Batch</th><th>Status</th>{actions.length > 0 && <th>Actions</th>}</tr></thead>
            <tbody>
              {data.results.map((row) => (
                <tr key={row.id}>
                  <td>{row.student_name}</td>
                  <td>{row.course_name}</td>
                  <td>{row.batch_name}, {row.timing}, from {row.start_date}</td>
                  <td>{row.status}</td>
                  {actions.length > 0 && (
                    <td>
                      {row.status === "pending" && actions.map((action) => (
                        <button key={action} disabled={busy} className="btn btn-sm btn-outline-primary me-1 text-capitalize"
                          onClick={() => act(row.id, action)}>{action}</button>
                      ))}
                    </td>
                  )}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
      {data?.previous && <button className="btn btn-link" onClick={() => setPage(page - 1)}>Previous</button>}
      {data?.next && <button className="btn btn-link" onClick={() => setPage(page + 1)}>Next</button>}
    </section>
  );
}

export function StudentDashboard() {
  return (
    <>
      <Enrollments title="My applications" empty="You have not applied to any course yet." actions={["cancel"]} />
      <Link className="btn btn-warning" to="/courses">Browse courses</Link>
    </>
  );
}

function Count({ label, url }) {
  const { data } = useApi(url);
  return (
    <div className="col-6 col-md-3">
      <div className="card card-body"><span className="h3">{data?.count ?? "..."}</span>{label}</div>
    </div>
  );
}

export function AdminDashboard() {
  const [changed, setChanged] = useState(0);
  return (
    <>
      <div className="row g-3 mb-4">
        {["students", "trainers", "courses", "batches"].map((name) => (
          <Count key={name} url={`/${name}/`} label={name[0].toUpperCase() + name.slice(1)} />
        ))}
      </div>
      <Enrollments title="Waiting for approval" empty="No applications are waiting."
        filter={{ status: "pending" }} actions={["approve", "reject"]} onChange={() => setChanged(changed + 1)} />
      <Enrollments key={changed} title="Approved students" empty="No approved students yet." filter={{ status: "approved" }} />
      <p>Add or edit courses, batches and trainers in the <a href="http://localhost:8000/admin/" target="_blank" rel="noreferrer">Django admin panel</a>.</p>
    </>
  );
}

function Batches({ trainerId }) {
  const { data, error } = useApi("/batches/", { trainer: trainerId });
  if (!data) return <p>{error || "Loading..."}</p>;
  if (data.count === 0) return <p>No batches are assigned to you yet.</p>;
  return (
    <ul className="list-group mb-4">
      {data.results.map((b) => (
        <li key={b.id} className="list-group-item">{b.course_name}: {b.name}, {b.timing}, starts {b.start_date}</li>
      ))}
    </ul>
  );
}

export function TrainerDashboard() {
  const { data, error } = useApi("/trainers/me/");
  return (
    <>
      <h2 className="h5">My batches</h2>
      {data ? <Batches trainerId={data.id} /> : <p>{error || "Loading..."}</p>}
      <Enrollments title="My students" empty="No approved students yet." />
    </>
  );
}
