export default function Toast({ type = "info", msg, onClose }) {
  const bg =
    type === "error"
      ? "bg-red-500/90"
      : type === "success"
      ? "bg-green-500/90"
      : "bg-accent/90";

  return (
    <div className="fixed top-4 right-4 z-50">
      <div className={`${bg} text-black px-4 py-2 rounded shadow`}>
        <div className="flex items-start gap-4">
          <span className="text-xs">{msg}</span>
          <button className="text-xs underline" onClick={onClose}>
            close
          </button>
        </div>
      </div>
    </div>
  );
}
