"use client";
import { useApiKey } from "../../context/ApiKeyContext.jsx";
import ApiKeyModal from "../../components/ApiKeyModal.jsx";

export default function EnterKeyPage() {
  const { apiKey } = useApiKey();
  return (
    <div className="flex items-center justify-center h-[calc(100vh-120px)]">
      {!apiKey ? (
        <ApiKeyModal force />
      ) : (
        <p className="text-center text-sm opacity-75">
          API key already set for this tab. Go to{" "}
          <a className="underline" href="/">
            home
          </a>
          .
        </p>
      )}
    </div>
  );
}
