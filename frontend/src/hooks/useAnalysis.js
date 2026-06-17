import {useState} from "react";
import toast from "react-hot-toast";
import {analyzeCase} from "../utils/api";

const HISTORY_KEY = "kanoon_case_history";

function saveHistory(result, payload) {
  const existing = JSON.parse(localStorage.getItem(HISTORY_KEY) || "[]");
  const next = [{
    ...result,
    saved_at: new Date().toISOString(),
    description: payload.description,
    location_city: payload.location_city,
    location_state: payload.location_state,
  }, ...existing.filter(item => item.analysis_id !== result.analysis_id)].slice(0, 25);
  localStorage.setItem(HISTORY_KEY, JSON.stringify(next));
}

export function useAnalysis() {
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");

  async function submit(payload) {
    setLoading(true);
    setError("");
    try {
      const data = await analyzeCase(payload);
      saveHistory(data, payload);
      setResult(data);
      return data;
    } catch (e) {
      setError(e.message);
      toast.error(e.message);
      throw e;
    } finally {
      setLoading(false);
    }
  }

  return {loading, result, error, submit, setResult};
}
