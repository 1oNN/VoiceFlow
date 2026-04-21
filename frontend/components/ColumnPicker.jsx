export default function ColumnPicker({ columns, selected, setSelected }) {
  const toggle = (c) => {
    if (selected.includes(c)) setSelected(selected.filter((x) => x !== c));
    else setSelected([...selected, c]);
  };

  const all = () => setSelected(columns);
  const none = () => setSelected([]);

  return (
    <div>
      <div className="flex items-center justify-between mb-2">
        <h3 className="text-sm font-medium">Columns</h3>
        <div className="flex gap-3 text-xs">
          <button className="underline" type="button" onClick={all}>
            All
          </button>
          <button className="underline" type="button" onClick={none}>
            None
          </button>
        </div>
      </div>
      <div className="grid grid-cols-2 gap-2 max-h-40 overflow-auto border border-neutral-700 rounded p-3 bg-bg">
        {columns.map((c) => (
          <label
            key={c}
            className="flex items-center gap-2 text-xs cursor-pointer"
          >
            <input
              type="checkbox"
              checked={selected.includes(c)}
              onChange={() => toggle(c)}
            />
            {c}
          </label>
        ))}
      </div>
    </div>
  );
}
