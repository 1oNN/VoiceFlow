"use client";

import { useState } from "react";
import { useApiKey } from "../context/ApiKeyContext.jsx";

export default function ApiKeyModal({ force = false }) {
  const { apiKey, saveKey } = useApiKey();
  const [val, setVal] = useState(apiKey || "");

  const submit = () => {
    let k = val.trim();
    if (k.startsWith("RETELL_API_KEY=")) {
      k = k.split("RETELL_API_KEY=")[1];
    }
    if (!k) return;
    saveKey(k);
    if (!force) {
      const home = "/";
      if (window.location.pathname !== home) window.location.href = home;
    }
  };

  return (
    <div
      className={`fixed inset-0 bg-black/70 flex items-center justify-center z-50 ${
        force ? "" : apiKey ? "hidden" : ""
      }`}
    >
      <div className="bg-card p-6 rounded-md border border-neutral-700 w-full max-w-md">
        <h2 className="text-xl mb-4 font-semibold">Enter Retell API Key</h2>
        <input
          type="password"
          className="w-full bg-bg border border-neutral-700 rounded p-2 text-sm mb-4"
          placeholder="RETELL_API_KEY=..."
          value={val}
          onChange={(e) => setVal(e.target.value)}
        />
        <button
          className="bg-accent text-black rounded px-4 py-2 font-medium w-full"
          onClick={submit}
        >
          Save
        </button>
      </div>
    </div>
  );
}
