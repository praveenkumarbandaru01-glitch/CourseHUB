import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import api from "./api";
import { useAuth } from "./AuthContext";
import useApi from "./useApi";

const status = (error) => <p className={error ? "text-danger" : ""}>{error || "Loading..."}</p>;
const price = (fee) => `₹${Number(fee).toLocaleString("en-IN")}`;

const CourseCard = ({ course }) => (
  <div className="col-md-4">
    <div className="card h-100">
      {course.image && <img src={course.image} className="card-img-top" alt="" />}
      <div className="card-body">
        <h2 className="h5">{course.name}</h2>
        <p>{course.category_name}, {course.duration_weeks} weeks, {price(course.fee)}</p>
        <Link className="btn btn-primary" to={`/courses/${course.id}`}>View details</Link>
      </div>
    </div>
  </div>
);

export function Home() {
  const { data, error } = useApi("/courses/");
  return (
    <>
      <h1>Learn job-ready IT skills</h1>
      <p>Choose a course, pick a batch and apply online.</p>
      <Link className="btn btn-warning mb-4" to="/courses">Explore courses</Link>
      {data ? <div className="row g-3">{data.results.slice(0, 3).map((c) => <CourseCard key={c.id} course={c} />)}</div> : status(error)}
    </>
  );
}

export function Courses() {
  const [query, setQuery] = useState({ search: "", category: "", level: "", ordering: "name", page: 1 });
  const { data, error } = useApi("/courses/", query);
  const categories = useApi("/categories/").data ?? [];
  const set = (name) => (e) => setQuery({ ...query, page: 1, [name]: e.target.value });

  const select = (name, label, options) => (
    <div className="col-md-3">
      <select className="form-select" aria-label={label} value={query[name]} onChange={set(name)}>
        {options.map(([value, text]) => <option key={value} value={value}>{text}</option>)}
      </select>
    </div>
  );

  return (
    <>
      <h1 className="h3">Courses</h1>
      <div className="row g-2 mb-3">
        <div className="col-md-3">
          <input className="form-control" placeholder="Search by name" value={query.search} onChange={set("search")} />
        </div>
        {select("category", "Category", [["", "All categories"], ...categories.map((c) => [c.id, c.name])])}
        {select("level", "Level", [["", "All levels"], ["beginner", "Beginner"], ["intermediate", "Intermediate"], ["advanced", "Advanced"]])}
        {select("ordering", "Sort by", [["name", "Name"], ["fee", "Lowest fee"], ["-fee", "Highest fee"], ["duration_weeks", "Shortest"]])}
      </div>
      {!data ? status(error) : (
        <>
          {data.count === 0 && <p>No courses match. Try a different search or filter.</p>}
          <div className="row g-3">{data.results.map((c) => <CourseCard key={c.id} course={c} />)}</div>
          {[["previous", -1, "Previous"], ["next", 1, "Next"]].map(([key, step, text]) => data[key] && (
            <button key={key} className="btn btn-outline-primary mt-3 me-2"
              onClick={() => setQuery({ ...query, page: query.page + step })}>{text}</button>
          ))}
        </>
      )}
    </>
  );
}

export function CourseDetail() {
  const { id } = useParams();
  const { user } = useAuth();
  const { data: course, error } = useApi(`/courses/${id}/`);
  const batches = useApi("/batches/", { course: id });
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);
  if (!course) return status(error);

  async function enroll(batch) {
    setBusy(true);
    try {
      await api.post("/enrollments/", { batch });
      setMessage("Application sent. It is waiting for admin approval.");
    } catch (err) {
      setMessage(Object.values(err.response?.data ?? { detail: "Could not apply. Try again." }).flat().join(" "));
    } finally {
      setBusy(false);
    }
  }

  return (
    <>
      <h1 className="h3">{course.name}</h1>
      <p>{course.description}</p>
      <p>{course.duration_weeks} weeks, {price(course.fee)}, {course.level} level</p>
      {course.prerequisites && <p>Prerequisites: {course.prerequisites}</p>}
      {course.syllabus.length > 0 && (
        <>
          <h2 className="h5">Syllabus</h2>
          <ol>{course.syllabus.map((m) => <li key={m.order}>{m.title}</li>)}</ol>
        </>
      )}
      <h2 className="h5">Batches</h2>
      {message && <div className="alert alert-info">{message}</div>}
      {!batches.data ? status(batches.error) : batches.data.results.length === 0 ? <p>No batches yet.</p> : (
        <ul className="list-group">
          {batches.data.results.map((b) => (
            <li key={b.id} className="list-group-item d-flex flex-wrap justify-content-between gap-2">
              <span>{b.name}, starts {b.start_date}, {b.timing}. Trainer: {b.trainer_name ?? "to be announced"}. Seats left: {b.seats_left}</span>
              {!user && <Link to="/login">Log in to enroll</Link>}
              {user?.role === "student" && (
                <button className="btn btn-warning btn-sm" disabled={busy || b.seats_left === 0} onClick={() => enroll(b.id)}>Enroll now</button>
              )}
            </li>
          ))}
        </ul>
      )}
    </>
  );
}

const TrainerCard = ({ trainer, children }) => (
  <div className="card h-100">
    {trainer.image && <img src={trainer.image} className="card-img-top" alt={trainer.full_name} />}
    <div className="card-body">
      <h2 className="h5">{trainer.full_name}</h2>
      <p>{trainer.specialization}, {trainer.experience_years} years of experience</p>
      <p>Teaches: {trainer.courses.join(", ") || "not assigned yet"}</p>
      {children}
    </div>
  </div>
);

export function Trainers() {
  const { data, error } = useApi("/trainers/");
  if (!data) return status(error);
  return (
    <>
      <h1 className="h3">Trainers</h1>
      {data.count === 0 && <p>No trainers have been added yet.</p>}
      <div className="row g-3">
        {data.results.map((t) => (
          <div className="col-md-4" key={t.id}>
            <TrainerCard trainer={t}><Link to={`/trainers/${t.id}`}>View profile</Link></TrainerCard>
          </div>
        ))}
      </div>
    </>
  );
}

export function TrainerProfile() {
  const { id } = useParams();
  const { data, error } = useApi(`/trainers/${id}/`);
  return data ? <TrainerCard trainer={data} /> : status(error);
}
