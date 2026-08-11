import { useEffect, useRef, useState, useCallback } from "react";

const API = "http://localhost:5000";

export function useSSE() {
  const [data, setData] = useState(null);
  const esRef = useRef(null);

  useEffect(() => {
    function connect() {
      const es = new EventSource(`${API}/stream`);
      esRef.current = es;
      es.onmessage = (e) => {
        try { setData(JSON.parse(e.data)); } catch {}
      };
      es.onerror = () => {
        es.close();
        setTimeout(connect, 2000); // reconnect
      };
    }
    connect();
    return () => esRef.current?.close();
  }, []);

  return data;
}

export function useApi() {
  const get = useCallback(async (path) => {
    const r = await fetch(`${API}${path}`);
    return r.json();
  }, []);

  const put = useCallback(async (path, body) => {
    const r = await fetch(`${API}${path}`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    return r.json();
  }, []);

  return { get, put, API };
}
