import { Link } from "react-router-dom";

export default function EmptyState({ title, description, actionLabel, actionTo, onAction }) {
  return (
    <div className="card" style={{ textAlign: "center", padding: "2.25rem 1.5rem" }}>
      <h3 style={{ marginTop: 0, marginBottom: "0.4rem" }}>{title}</h3>
      <p style={{ color: "var(--text-muted)", maxWidth: "480px", margin: "0 auto 1.2rem" }}>
        {description}
      </p>
      {actionLabel && actionTo && (
        <Link to={actionTo} className="btn btn-primary">
          {actionLabel}
        </Link>
      )}
      {actionLabel && onAction && !actionTo && (
        <button type="button" className="btn btn-primary" onClick={onAction}>
          {actionLabel}
        </button>
      )}
    </div>
  );
}
