"use client";

import { useApiKey } from "../context/ApiKeyContext.jsx";

export default function Header() {
  const { clearKey } = useApiKey();

  return (
    <header className="w-full bg-card border-b border-neutral-800 py-3 px-4 flex items-center justify-between">
      <div className="flex items-center gap-2">
        <img src="/logo.svg" alt="logo" className="w-7 h-7" />
        <span className="font-semibold text-sm">Retell Exporter</span>
      </div>

      <nav className="flex gap-3 items-center text-xs">
        <a href="/" className="hover:underline">Home</a>
        <a href="/enter-key" className="hover:underline">Set API Key</a>
        <button
          onClick={clearKey}
          className="text-red-400 hover:underline"
          title="Remove key (current tab)"
        >
          Clear Key
        </button>
      </nav>
    </header>
  );
}
