"use client";

import { useEffect } from "react";

export default function useSSE(url, onMessage) {
  useEffect(() => {
    if (!url) return;
    const es = new EventSource(url);
    es.onmessage = (e) => onMessage(e.data);
    return () => es.close();
  }, [url, onMessage]);
}
