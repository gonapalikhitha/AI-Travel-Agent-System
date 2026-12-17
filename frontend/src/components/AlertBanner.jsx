export default function AlertBanner({ type = "info", message, onDismiss }) {
  if (!message) return null;

  return (
    <div className={`alert alert-${type}`} role="alert" style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: "0.75rem" }}>
      <span>{message}</span>
      {onDismiss && (
        <button
          type="button"
          className="btn btn-secondary btn-sm"
          onClick={onDismiss}
          aria-label="Dismiss message"
        >
          Dismiss
        </button>
      )}
    </div>
  );
}
