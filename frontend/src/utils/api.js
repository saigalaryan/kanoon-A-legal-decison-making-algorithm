import axios from "axios";
import {API_BASE, API_BASES} from "./constants";

const timeout = 60000;
export const api = axios.create({baseURL: API_BASE, timeout});

function messageFrom(error) {
  return error.response?.data?.detail?.message
    || error.response?.data?.message
    || error.message
    || "API request failed";
}

function shouldTryNext(error) {
  return !error.response || error.code === "ECONNABORTED" || error.message === "Network Error";
}

async function requestWithFallback(config) {
  const errors = [];
  for (const baseURL of API_BASES) {
    try {
      const response = await axios.request({...config, baseURL, timeout});
      return response.data;
    } catch (error) {
      errors.push(`${baseURL}: ${messageFrom(error)}`);
      if (!shouldTryNext(error)) {
        throw new Error(messageFrom(error));
      }
    }
  }
  throw new Error(`Cannot reach KANOON API. Tried: ${errors.join(" | ")}`);
}

api.interceptors.response.use(r => r, err => Promise.reject(new Error(messageFrom(err))));
export const analyzeCase = p => requestWithFallback({method: "post", url: "/api/analyze", data: p});
export const getDatabaseStatus = () => requestWithFallback({method: "get", url: "/api/database/status"});
export const getStats = p => requestWithFallback({method: "get", url: "/api/stats", params: p});
export const getCrimeTypes = () => requestWithFallback({method: "get", url: "/api/crime-types"});
export const getLawyers = p => requestWithFallback({method: "get", url: "/api/lawyers", params: p});
export const getStations = p => requestWithFallback({method: "get", url: "/api/nearby-stations", params: p});
export const getHistory = sessionId => requestWithFallback({method: "get", url: `/api/history/${sessionId}`});
export async function downloadPdf(sessionId) {
  const errors = [];
  for (const baseURL of API_BASES) {
    try {
      const response = await axios.request({
        method: "get",
        url: "/api/generate-pdf",
        params: {session_id: sessionId},
        baseURL,
        timeout,
        responseType: "blob",
      });
      return response.data;
    } catch (error) {
      errors.push(`${baseURL}: ${messageFrom(error)}`);
      if (!shouldTryNext(error)) throw new Error(messageFrom(error));
    }
  }
  throw new Error(`Cannot download PDF. Tried: ${errors.join(" | ")}`);
}
