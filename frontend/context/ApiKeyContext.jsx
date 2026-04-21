"use client";

import { createContext, useContext, useEffect, useState } from "react";

const ApiKeyContext = createContext(null);

export function ApiKeyProvider({ children }) {
  const [apiKey, setApiKey] = useState(null);

  // Read from sessionStorage on mount
  useEffect(() => {
    const v = sessionStorage.getItem("RETELL_API_KEY");
    if (v) setApiKey(v);
    // Clear on tab close
    const clear = () => sessionStorage.removeItem("RETELL_API_KEY");
    window.addEventListener("beforeunload", clear);
    return () => window.removeEventListener("beforeunload", clear);
  }, []);

  const saveKey = (key) => {
    sessionStorage.setItem("RETELL_API_KEY", key);
    setApiKey(key);
  };

  const clearKey = () => {
    sessionStorage.removeItem("RETELL_API_KEY");
    setApiKey(null);
  };

  return (
    <ApiKeyContext.Provider value={{ apiKey, saveKey, clearKey }}>
      {children}
    </ApiKeyContext.Provider>
  );
}

export function useApiKey() {
  const ctx = useContext(ApiKeyContext);
  if (!ctx) throw new Error("useApiKey must be used inside ApiKeyProvider");
  return ctx;
}
