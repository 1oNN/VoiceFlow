export default function LogViewer({ lines }) {
  return (
    <div className="bg-card border border-neutral-800 rounded p-4 max-h-80 overflow-auto text-xs font-mono whitespace-pre-wrap">
      {lines.map((l, i) => (
        <div key={i}>{l}</div>
      ))}
    </div>
  );
}
