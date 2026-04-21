"use client";
import { useState } from "react";
import ColumnPicker from "./ColumnPicker";
import { startRun } from "../lib/api";

export default function Form({ onStart, apiKey, columns, setColumns }) {
  const [exportRoot, setExportRoot] = useState("./exports");
  const [sinceIso, setSinceIso] = useState("");
  const [untilIso, setUntilIso] = useState("");
  const [limit, setLimit] = useState(250);
  const [loading, setLoading] = useState(false);

  async function submit(e) {
    e.preventDefault();
    setLoading(true);
    try {
      const { job_id } = await startRun(
        {
          export_root: exportRoot,
          since_iso: sinceIso || null,
          until_iso: untilIso || null,
          limit,
          selected_columns: columns.length ? columns : null,
          api_key: apiKey,
        },
        apiKey
      );
      onStart(job_id);
    } catch (err) {
      alert(err.message || err);
    } finally {
      setLoading(false);
    }
  }

  return (
    <form onSubmit={submit} className="space-y-4 bg-white p-6 rounded shadow">
      <label className="block">
        <span className="text-sm font-medium">Export root path:</span>
        <input
          className="border w-full p-2 rounded"
          value={exportRoot}
          onChange={(e) => setExportRoot(e.target.value)}
        />
      </label>

      <label className="block">
        <span className="text-sm font-medium">Since ISO (UTC):</span>
        <input
          placeholder="2025-07-01T00:00:00Z"
          className="border w-full p-2 rounded"
          value={sinceIso}
          onChange={(e) => setSinceIso(e.target.value)}
        />
      </label>

      <label className="block">
        <span className="text-sm font-medium">Until ISO (UTC):</span>
        <input
          placeholder="2025-07-24T00:00:00Z"
          className="border w-full p-2 rounded"
          value={untilIso}
          onChange={(e) => setUntilIso(e.target.value)}
        />
      </label>

      <label className="block">
        <span className="text-sm font-medium">Items / page:</span>
        <input
          type="number"
          className="border p-2 rounded w-28"
          value={limit}
          min={1}
          max={1000}
          onChange={(e) => setLimit(Number(e.target.value))}
        />
      </label>

      <ColumnPicker value={columns} onChange={setColumns} apiKey={apiKey} />

      <button
        type="submit"
        disabled={loading}
        className="bg-green-600 text-white py-2 px-4 rounded hover:bg-green-700 disabled:opacity-50"
      >
        {loading ? "Starting…" : "Run export → transcribe"}
      </button>
    </form>
  );
}
