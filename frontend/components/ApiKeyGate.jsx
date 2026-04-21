"use client";
import { useState } from "react";
import { useApiKey } from "../context/ApiKeyContext";

export default function ApiKeyGate() {
  const { apiKey, setApiKey } = useApiKey();
  const [val, setVal] = useState(apiKey || "");

  const save = (e) => {
    e.preventDefault();
    const cleaned = val.trim().startsWith("RETELL_API_KEY=")
      ? val.trim().split("=", 2)[1]
      : val.trim();
    if (!cleaned) return alert("Enter a key");
    setApiKey(cleaned);
  };

  if (apiKey) return null;
  return (
    <form onSubmit={save} className="max-w-md mx-auto mt-20 p-4 bg-white rounded shadow">
      <h2 className="text-lg font-semibold mb-2">Enter your Retell API key</h2>
      <input
        type="password"
        value={val}
        onChange={(e) => setVal(e.target.value)}
        className="border p-2 w-full rounded mb-4"
      />
      <button className="bg-blue-600 text-white rounded py-2 px-4">Save</button>
    </form>
  );
}
