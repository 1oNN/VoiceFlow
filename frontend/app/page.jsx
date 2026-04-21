"use client";

import { useEffect, useState } from "react";
import { useApiKey } from "../context/ApiKeyContext.jsx";
import {
  getColumns,
  startRun,
  getProgress,
  getSummary,
  subscribeLogs,
  cancelJob,
} from "../lib/api.js";
import ColumnPicker from "../components/ColumnPicker.jsx";
import ProgressPanel from "../components/ProgressPanel.jsx";
import LogViewer from "../components/LogViewer.jsx";
import Toast from "../components/Toast.jsx";
import ApiKeyModal from "../components/ApiKeyModal.jsx";

export default function HomePage() {
  const { apiKey } = useApiKey();
  const [columns, setColumns] = useState([]);
  const [selectedCols, setSelectedCols] = useState([]);
  const [exportRoot, setExportRoot] = useState("./exports");
  const [since, setSince] = useState("");
  const [until, setUntil] = useState("");
  const [limit, setLimit] = useState(250);

  const [jobId, setJobId] = useState(null);
  const [logs, setLogs] = useState([]);
  const [progress, setProgress] = useState({
    percent: 0,
    stage: "idle",
    current: 0,
    total: 0,
  });
  const [summary, setSummary] = useState(null);
  const [toast, setToast] = useState(null);
  const [stopFn, setStopFn] = useState(null);

  useEffect(() => {
    if (!apiKey) return; // wait for key
    getColumns(apiKey)
      .then((data) => {
        setColumns(data.columns || []);
        setSelectedCols(data.columns || []);
      })
      .catch((err) => setToast({ type: "error", msg: err.message }));
  }, [apiKey]);

  const start = async () => {
    try {
      const payload = {
        export_root: exportRoot,
        since_iso: since || null,
        until_iso: until || null,
        limit: Number(limit),
        selected_columns: selectedCols,
        api_key: apiKey,
      };

      const { job_id } = await startRun(payload);
      setJobId(job_id);

      // Subscribe logs
      const unsub = subscribeLogs(job_id, (line) =>
        setLogs((prev) => [...prev, line])
      );
      setStopFn(() => unsub);

      // Poll progress
      const interval = setInterval(async () => {
        try {
          const p = await getProgress(job_id);
          setProgress({
            percent: p.percent || 0,
            stage: p.stage || "unknown",
            current: p.current || 0,
            total: p.total || 0,
          });
          if (p.stage === "transcribe" && p.percent >= 100) {
            const s = await getSummary(job_id);
            setSummary(s);
            clearInterval(interval);
            unsub();
          }
        } catch (err) {
          setToast({ type: "error", msg: err.message });
          clearInterval(interval);
          unsub();
        }
      }, 1500);
    } catch (err) {
      setToast({ type: "error", msg: err.message });
    }
  };

  const stop = async () => {
    if (!jobId) return;
    try {
      await cancelJob(jobId);
    } catch (_) {
      // backend may not implement; still stop locally
    }
    if (stopFn) stopFn();
    setToast({ type: "info", msg: "Job canceled." });
    setJobId(null);
    setProgress({ percent: 0, stage: "idle", current: 0, total: 0 });
  };

  if (!apiKey) return <ApiKeyModal force />;

  return (
    <div className="max-w-4xl mx-auto px-4 py-6">
      {toast && <Toast {...toast} onClose={() => setToast(null)} />}
      <h1 className="text-2xl font-semibold mb-6">
        Retell Export + Transcribe
      </h1>

      {!jobId && !summary && (
        <div className="space-y-6 bg-card p-6 rounded-md border border-neutral-800">
          <div className="flex flex-col gap-3">
            <label className="text-sm">Export Root (server path):</label>
            <input
              className="bg-bg border border-neutral-700 rounded p-2 text-sm"
              value={exportRoot}
              onChange={(e) => setExportRoot(e.target.value)}
            />
            <div className="flex gap-4">
              <div className="flex flex-col gap-1">
                <label className="text-sm">Since ISO (optional):</label>
                <input
                  className="bg-bg border border-neutral-700 rounded p-2 text-sm"
                  placeholder="2025-01-01T00:00:00Z"
                  value={since}
                  onChange={(e) => setSince(e.target.value)}
                />
              </div>
              <div className="flex flex-col gap-1">
                <label className="text-sm">Until ISO (optional):</label>
                <input
                  className="bg-bg border border-neutral-700 rounded p-2 text-sm"
                  placeholder="2025-07-01T00:00:00Z"
                  value={until}
                  onChange={(e) => setUntil(e.target.value)}
                />
              </div>
              <div className="flex flex-col gap-1 w-24">
                <label className="text-sm">Limit:</label>
                <input
                  type="number"
                  min="1"
                  max="1000"
                  className="bg-bg border border-neutral-700 rounded p-2 text-sm"
                  value={limit}
                  onChange={(e) => setLimit(e.target.value)}
                />
              </div>
            </div>
          </div>

          <ColumnPicker
            columns={columns}
            selected={selectedCols}
            setSelected={setSelectedCols}
          />

          <button
            onClick={start}
            className="bg-accent hover:bg-cyan-500 transition text-black font-semibold py-2 px-4 rounded"
          >
            Run export → transcribe
          </button>
        </div>
      )}

      {jobId && (
        <>
          <ProgressPanel progress={progress} onCancel={stop} />
          <LogViewer lines={logs} />
        </>
      )}

      {summary && (
        <div className="mt-8 bg-card p-6 rounded border border-neutral-800">
          <h2 className="text-xl mb-2 font-semibold">Finished!</h2>
          <pre className="text-xs overflow-auto max-h-96 whitespace-pre-wrap">
            {JSON.stringify(summary, null, 2)}
          </pre>
          <div className="mt-4 flex gap-4">
            <a
              href={
                summary.csv_path
                  ? `/api/file?path=${encodeURIComponent(summary.csv_path)}`
                  : "#"
              }
              className="underline text-accent text-sm"
            >
              Download CSV
            </a>
            <a
              href={
                summary.log_file
                  ? `/api/file?path=${encodeURIComponent(summary.log_file)}`
                  : "#"
              }
              className="underline text-accent text-sm"
            >
              Download Log
            </a>
          </div>
          <button
            className="mt-6 bg-accent text-black px-4 py-2 rounded font-medium"
            onClick={() => {
              setSummary(null);
              setLogs([]);
              setProgress({ percent: 0, stage: "idle", current: 0, total: 0 });
              setJobId(null);
            }}
          >
            New Run
          </button>
        </div>
      )}
    </div>
  );
}
