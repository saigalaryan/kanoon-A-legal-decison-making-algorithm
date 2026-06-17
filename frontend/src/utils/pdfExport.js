import {API_BASE} from "./constants";export function pdfUrl(sessionId){return `${API_BASE}/api/generate-pdf?session_id=${encodeURIComponent(sessionId)}`;}
