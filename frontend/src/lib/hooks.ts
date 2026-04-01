"use client";

import { useEffect, useRef, useState, useCallback } from "react";
import { getTaste, getMemoryLane, generateAnalysis } from "./api";
import type { AnalysisSnapshot, MemoryLane } from "@/types";

/**
 * Polls a fetch function every `intervalMs` until the result's `is_stale`
 * field is false, then fires `onFresh`. Stops when `active` goes false.
 */
function usePollUntilFresh<T extends { is_stale?: boolean }>(
  active: boolean,
  fetcher: () => Promise<T | null>,
  onFresh: (result: T) => void,
  intervalMs = 2500
) {
  const timerRef = useRef<ReturnType<typeof setInterval>>();

  useEffect(() => {
    if (!active) {
      clearInterval(timerRef.current);
      return;
    }
    timerRef.current = setInterval(async () => {
      try {
        const result = await fetcher();
        if (result && !result.is_stale) {
          clearInterval(timerRef.current);
          onFresh(result);
        }
      } catch {
        // ignore transient errors during polling
      }
    }, intervalMs);
    return () => clearInterval(timerRef.current);
  }, [active, fetcher, onFresh, intervalMs]);
}


// ---------------------------------------------------------------------------
// useAnalysis — Taste page hook
// ---------------------------------------------------------------------------

export function useAnalysis() {
  const [data, setData] = useState<AnalysisSnapshot | null>(null);
  const [loading, setLoading] = useState(true);
  const [updating, setUpdating] = useState(false);

  const load = useCallback(async () => {
    try {
      const snap = await getTaste();
      setData(snap);
      return snap;
    } catch {
      return null;
    }
  }, []);

  const triggerAndPoll = useCallback(async () => {
    setUpdating(true);
    try {
      await generateAnalysis();
    } catch {
      // best-effort
    }
  }, []);

  const onFresh = useCallback((snap: AnalysisSnapshot) => {
    setUpdating(false);
    setData(snap);
  }, []);

  usePollUntilFresh(updating, getTaste, onFresh);

  // Initial load + auto-trigger if stale
  useEffect(() => {
    setLoading(true);
    load()
      .then((snap) => {
        if (snap?.is_stale) triggerAndPoll();
      })
      .finally(() => setLoading(false));
  }, []); // eslint-disable-line

  // Re-check when tab regains focus
  useEffect(() => {
    const onVisible = () => {
      if (document.visibilityState === "visible") {
        load().then((snap) => {
          if (snap?.is_stale && !updating) triggerAndPoll();
        });
      }
    };
    document.addEventListener("visibilitychange", onVisible);
    return () => document.removeEventListener("visibilitychange", onVisible);
  }, [load, triggerAndPoll, updating]);

  return { data, loading, updating, refresh: triggerAndPoll };
}


// ---------------------------------------------------------------------------
// useMemoryLane — Memory Lane page hook
// ---------------------------------------------------------------------------

export function useMemoryLane() {
  const [data, setData] = useState<MemoryLane | null>(null);
  const [loading, setLoading] = useState(true);
  const [updating, setUpdating] = useState(false);

  const load = useCallback(async () => {
    try {
      const d = await getMemoryLane();
      setData(d);
      return d;
    } catch {
      return null;
    } finally {
      setLoading(false);
    }
  }, []);

  const triggerAndPoll = useCallback(async () => {
    setUpdating(true);
    try {
      await generateAnalysis();
    } catch {
      // best-effort
    }
  }, []);

  const onFresh = useCallback((result: MemoryLane) => {
    setUpdating(false);
    setData(result);
  }, []);

  usePollUntilFresh(updating, getMemoryLane, onFresh);

  // Initial load + auto-trigger if stale
  useEffect(() => {
    setLoading(true);
    load()
      .then((d) => {
        if (d?.is_stale) triggerAndPoll();
      });
  }, []); // eslint-disable-line

  // Re-check when tab regains focus
  useEffect(() => {
    const onVisible = () => {
      if (document.visibilityState === "visible") {
        load().then((d) => {
          if (d?.is_stale && !updating) triggerAndPoll();
        });
      }
    };
    document.addEventListener("visibilitychange", onVisible);
    return () => document.removeEventListener("visibilitychange", onVisible);
  }, [load, triggerAndPoll, updating]);

  return { data, loading, updating, reload: load };
}
