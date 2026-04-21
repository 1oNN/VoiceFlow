export default function ProgressPanel({ progress, onCancel }) {
  const pct = Math.min(100, Math.floor(progress.percent || 0));
  return (
    <div className="bg-card border border-neutral-800 rounded p-4 mb-4">
      <div className="flex justify-between text-sm mb-2">
        <span>Stage: {progress.stage}</span>
        <span>
          {progress.current}/{progress.total}
        </span>
      </div>
      <div className="w-full bg-neutral-900 rounded h-2 overflow-hidden mb-3">
        <div
          className="bg-accent h-2 transition-all"
          style={{ width: pct + "%" }}
        ></div>
      </div>
      <button
        onClick={onCancel}
        className="text-xs text-red-400 hover:underline"
      >
        Cancel
      </button>
    </div>
  );
}
