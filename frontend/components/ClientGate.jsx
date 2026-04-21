"use client";
import { ApiKeyProvider, useApiKey } from "../context/ApiKeyContext";
import { usePathname, useRouter } from "next/navigation";
import { useEffect } from "react";

function GateInner({ children }) {
  const { apiKey, ready } = useApiKey();
  const pathname = usePathname();
  const router = useRouter();

  useEffect(() => {
    if (!ready) return;
    if (!apiKey && pathname !== "/enter-key") {
      router.replace("/enter-key");
    }
    if (apiKey && pathname === "/enter-key") {
      router.replace("/");
    }
  }, [apiKey, ready, pathname, router]);

  // render nothing until we've checked storage
  if (!ready) return null;
  // On /enter-key, render as-is so user can input key
  return children;
}

export default function ClientGate({ children }) {
  return (
    <ApiKeyProvider>
      <GateInner>{children}</GateInner>
    </ApiKeyProvider>
  );
}
