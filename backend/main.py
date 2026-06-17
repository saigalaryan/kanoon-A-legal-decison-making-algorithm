from __future__ import annotations

import asyncio
from typing import Optional

from fastapi import FastAPI, Query, Request, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response
try:
    from slowapi.errors import RateLimitExceeded
    from slowapi.middleware import SlowAPIMiddleware
except ModuleNotFoundError:
    RateLimitExceeded = None
    SlowAPIMiddleware = None

from config import INDIAN_KANOON_API_KEY, settings
from exceptions import KanoonError
from middleware import limiter
from schemas import AnalyzeRequest
from websocket_manager import manager

app = FastAPI(title="KANOON API", version="1.0.0")
ANALYSIS_CACHE = {}
app.state.limiter = limiter
if RateLimitExceeded is not None:
    app.add_exception_handler(RateLimitExceeded, lambda request, exc: Response("Rate limit exceeded", status_code=429))
if SlowAPIMiddleware is not None:
    app.add_middleware(SlowAPIMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_origin_regex=r"^https?://(localhost|127\.0\.0\.1):\d+$",
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup() -> None:
    try:
        from models import init_db
        init_db()
    except ModuleNotFoundError:
        pass


@app.exception_handler(KanoonError)
async def kanoon_exception_handler(request: Request, exc: KanoonError):
    http = exc.as_http()
    return JSONResponse(content=http.detail, status_code=http.status_code)


@app.exception_handler(RuntimeError)
async def runtime_exception_handler(request: Request, exc: RuntimeError):
    return JSONResponse(content={"code": "runtime_error", "message": str(exc)}, status_code=500)


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "KANOON"}


@app.get("/api/database/status")
def database_status():
    from pathlib import Path
    from simple_data_service import csv_record_count, csv_record_count_many

    ncrb_file = Path(settings.ncrb_data_path) / "normalized_ncrb.csv"
    case_files = sorted(Path(settings.cases_data_path).parent.glob("*.csv"))
    status = {
        "ncrb": {"ready": ncrb_file.exists(), "records": csv_record_count(ncrb_file)},
        "ipc_sections": {"ready": Path(settings.ipc_data_path).exists(), "records": csv_record_count(Path(settings.ipc_data_path))},
        "cases": {"ready": bool(case_files), "records": csv_record_count_many(case_files), "files": [path.name for path in case_files]},
        "police_stations": {"ready": Path(settings.police_stations_path).exists(), "records": csv_record_count(Path(settings.police_stations_path))},
    }
    if status["cases"]["records"] < settings.min_cases_in_database:
        status["cases"]["message"] = f"Need at least {settings.min_cases_in_database} case records."
    return status


@app.get("/api/cases/coverage")
def cases_coverage():
    import csv
    from collections import Counter, defaultdict
    from pathlib import Path

    def source_label(row: dict, filename: str) -> str:
        case_id = str(row.get("case_id", "")).lower()
        source_query = str(row.get("source_query", "")).lower()
        source_url = str(row.get("source_url", "")).lower()
        if case_id.startswith("aws-") or "aws open data" in source_query or "amazonaws.com" in source_url:
            return "AWS Open Data judgments"
        if case_id.startswith("curated-") or "curated" in source_query:
            return "Curated source-linked cases"
        if case_id.startswith("public-bail-"):
            return "Public bail judgments"
        if case_id.startswith("demo-coverage-") or "demo" in filename.lower():
            return "Coverage patterns"
        return "Local imported cases"

    files = sorted(Path(settings.cases_data_path).parent.glob("*.csv"))
    by_source = Counter()
    by_crime = Counter()
    source_crime = defaultdict(Counter)
    for path in files:
        with path.open("r", encoding="utf-8-sig", errors="replace", newline="") as handle:
            for row in csv.DictReader(handle):
                source = source_label(row, path.name)
                crime = row.get("crime_type") or "Unknown"
                by_source[source] += 1
                by_crime[crime] += 1
                source_crime[source][crime] += 1
    return {
        "total_records": sum(by_source.values()),
        "sources": [{"source": source, "records": count} for source, count in by_source.most_common()],
        "top_crimes": [{"crime_type": crime, "records": count} for crime, count in by_crime.most_common(20)],
        "source_crime_matrix": {
            source: [{"crime_type": crime, "records": count} for crime, count in counts.most_common(12)]
            for source, counts in source_crime.items()
        },
        "note": "Source-linked rows are preferred by the similar-case matcher; coverage patterns are used only when real matches are sparse.",
    }


@app.post("/api/analyze")
async def analyze(request: Request, payload: AnalyzeRequest):
    from uuid import uuid4
    session_id = str(uuid4())
    await manager.send_progress(session_id, "translating", 10, "Preparing language and input")
    if payload.audio_base64:
        try:
            from voice_processor import VoiceProcessor
            voice = VoiceProcessor().transcribe(payload.audio_base64, payload.language)
            payload.description = f"{payload.description}\n\nVoice transcript: {voice['text']}"
        except Exception:
            pass
    await manager.send_progress(session_id, "embedding", 25, "Creating semantic embedding")
    try:
        if settings.openrouter_api_key:
            from rag_pipeline import KanoonRAGPipeline
            pipeline = KanoonRAGPipeline()
            await manager.send_progress(session_id, "retrieving", 45, "Retrieving real legal context")
            response = pipeline.analyze_crime(payload, session_id)
        else:
            raise RuntimeError("OPENROUTER_API_KEY not configured; using local CSV analysis.")
    except Exception:
        from local_analysis import LocalAnalysisEngine
        await manager.send_progress(session_id, "retrieving", 45, "Using local CSV legal datasets")
        response = LocalAnalysisEngine().analyze(payload, session_id)
    await manager.send_progress(session_id, "analyzing", 70, "Finalizing legal analysis")
    ANALYSIS_CACHE[session_id] = response
    try:
        from session_manager import SessionManager
        SessionManager().save_analysis(session_id, payload.description, response)
    except Exception:
        pass
    await manager.send_progress(session_id, "complete", 100, "Complete", response.model_dump())
    return response


@app.get("/api/stats")
def stats(crime_type: Optional[str] = None, state: Optional[str] = None, year: Optional[int] = None):
    from simple_data_service import ncrb_rows

    rows = ncrb_rows(crime_type, state, year)
    has_chargesheeted = any(int(row.get("cases_chargesheeted") or 0) for row in rows)
    has_convicted = any(int(row.get("cases_convicted") or 0) for row in rows)
    return {
        "source": "NCRB, Government of India",
        "total_cases": sum(row["cases_registered"] for row in rows),
        "rows": rows,
        "metadata": {
            "filters": {"crime_type": crime_type, "state": state, "year": year},
            "row_count": len(rows),
            "available_fields": {
                "cases_registered": True,
                "cases_chargesheeted": has_chargesheeted,
                "cases_convicted": has_convicted,
            },
            "data_note": "Bundled normalized NCRB CSV is used as the local source. Blank numeric fields are treated as unavailable, not as zero.",
        },
    }


@app.get("/api/crime-types")
def crime_types():
    from simple_data_service import crime_type_counts
    return crime_type_counts()


@app.get("/api/cases/search")
async def cases_search(query: str, crime_type: Optional[str] = None, limit: int = Query(10, ge=1, le=25)):
    import aiohttp

    settings.require_indian_kanoon()
    params = {"formInput": f"{query} {crime_type or ''}".strip(), "pagenum": "0"}
    headers = {"Authorization": f"Token {INDIAN_KANOON_API_KEY}"}
    last_error = None
    for attempt in range(3):
        try:
            async with aiohttp.ClientSession(headers=headers) as session:
                async with session.get("https://api.indiankanoon.org/search/", params=params, timeout=30) as response:
                    if response.status == 429:
                        await asyncio.sleep(2**attempt)
                        continue
                    response.raise_for_status()
                    data = await response.json()
                    return data.get("docs", data)[:limit] if isinstance(data, dict) else data
        except Exception as exc:
            last_error = exc
            await asyncio.sleep(2**attempt)
    raise RuntimeError(f"Indian Kanoon API failed after retries: {last_error}")


@app.get("/api/lawyers")
def lawyers(crime_type: Optional[str] = None, city: Optional[str] = None, language: Optional[str] = None):
    from lawyer_directory import LawyerDirectory

    return LawyerDirectory().search(crime_type, city, language)


@app.get("/api/nearby-stations")
def nearby_stations(lat: float, lng: float, limit: int = Query(10, ge=1, le=25)):
    import csv
    import math
    from pathlib import Path

    def distance_km(a_lat, a_lng, b_lat, b_lng):
        radius = 6371.0
        p1, p2 = math.radians(a_lat), math.radians(b_lat)
        d_phi = math.radians(b_lat - a_lat)
        d_lam = math.radians(b_lng - a_lng)
        value = math.sin(d_phi / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(d_lam / 2) ** 2
        return radius * 2 * math.atan2(math.sqrt(value), math.sqrt(1 - value))

    path = Path(settings.police_stations_path)
    rows = []
    with path.open("r", encoding="utf-8-sig", errors="replace", newline="") as handle:
        for row in csv.DictReader(handle):
            try:
                row["distance_km"] = round(distance_km(lat, lng, float(row["latitude"]), float(row["longitude"])), 2)
                row["source"] = "KANOON police station CSV"
                rows.append(row)
            except ValueError:
                continue
    return sorted(rows, key=lambda item: item["distance_km"])[:limit]


@app.get("/api/generate-pdf")
@app.post("/api/generate-pdf")
def generate_pdf(session_id: str):
    from pdf_generator import PDFReportGenerator
    try:
        from session_manager import SessionManager
        analysis = SessionManager().last_analysis(session_id)
    except Exception:
        analysis = ANALYSIS_CACHE.get(session_id)
    if analysis is None:
        raise RuntimeError("No analysis found for this session. Run analysis again before downloading PDF.")
    pdf = PDFReportGenerator().generate(analysis, "en")
    return Response(pdf, media_type="application/pdf", headers={"Content-Disposition": f"attachment; filename=kanoon-{analysis.analysis_id}.pdf"})


@app.get("/api/history/{session_id}")
def history(session_id: str):
    try:
        from session_manager import SessionManager
        return SessionManager().history(session_id)
    except Exception:
        analysis = ANALYSIS_CACHE.get(session_id)
        return [analysis.model_dump()] if analysis else []


@app.websocket("/ws/analysis/{session_id}")
async def analysis_ws(websocket: WebSocket, session_id: str):
    await manager.connect(session_id, websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(session_id, websocket)
