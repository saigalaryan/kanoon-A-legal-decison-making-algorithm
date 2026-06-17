# KANOON

KANOON is a full-stack Indian legal crime analysis system using FastAPI, React, ChromaDB, sentence-transformers, OpenRouter, NCRB statistics, verified legal section data, case data, and police-station location data.

KANOON keeps official/statistical data source-bound and separates demo coverage from real judgments. `local_imported_cases.csv` contains imported public judgment metadata; `demo_coverage_cases.csv` is clearly labeled synthetic coverage data for presentation retrieval across major crime types and Indian states/UTs.

## Prerequisites

- Python 3.10+
- Node.js 18+
- FFmpeg for `pydub` audio conversion
- Valid API keys for OpenRouter, Indian Kanoon, and Twilio if alerts are enabled

## Backend Setup

```bash
cd kanoon/backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy ..\.env.example .env
```

Fill every required value in `.env`.

For AI analysis, add:

```text
OPENROUTER_API_KEY=<your OpenRouter key>
OPENROUTER_MODEL=openrouter/free
```

Download official NCRB data from:

```text
https://ncrb.gov.in/crime-in-india-year-wise.html
```

Place NCRB CSV/XLSX files in:

```text
backend/datasets/ncrb/
```

For the public links already supplied in this project, download and normalize them with:

```bash
cd kanoon/backend
python source_downloader.py download
python ncrb_normalizer.py
```

This writes `backend/datasets/ncrb/normalized_ncrb.csv` and keeps raw source provenance in `backend/datasets/raw/provenance.json`.

Populate these CSV files from verified sources only:

```text
backend/datasets/ipc/ipc_sections.csv
backend/datasets/cases/landmark_cases.csv
backend/datasets/locations/police_stations.csv
```

To build a 3500+ case database for demos, this repo includes 1500 imported public judgment records plus 2000 clearly labeled demo coverage rows across major crime categories and states/UTs.

To build a 1500+ real case database from Indian Kanoon search metadata:

```bash
python case_database.py import-indian-kanoon --target 1500
```

This requires `INDIAN_KANOON_API_KEY`. The importer stores only returned source metadata and source URLs; it does not invent outcomes, victim details, or accused details.

No-paid-key option:

```bash
python case_database.py import-supreme-court --target 1500
```

This imports real Supreme Court judgment records from the public `sinhal/Indian_Supreme_Court_Judgments` Hugging Face dataset, sourced from the Supreme Court government website.

If Hugging Face is slow from your network, use the lighter GitHub CSV fallback:

```bash
python case_database.py import-github-supreme-court --target 1500
```

Police-station data should come from data.gov.in. Indian Kanoon API access is documented at `https://api.indiankanoon.org`.

Ingest real data:

```bash
python ingest_real_data.py
```

Run the API:

```bash
uvicorn main:app --reload --port 8000
```

## Frontend Setup

```bash
cd kanoon/frontend
npm install
npm run dev
```

Open `http://localhost:5173`.

## CLI Examples

```bash
python cli.py analyze "A detailed incident description of at least fifty characters." --lang en
python cli.py search --crime-type Theft --state Maharashtra --year 2022
python cli.py ipc --section 302
python cli.py stats --state Delhi
python cli.py nearby --lat 28.6139 --lng 77.2090
python cli.py history --session-id <session-id>
python cli.py export --session-id <session-id> --format pdf
```

## API Endpoints

- `POST /api/analyze`
- `GET /api/stats`
- `GET /api/crime-types`
- `GET /api/cases/search`
- `GET /api/lawyers`
- `GET /api/nearby-stations`
- `POST /api/generate-pdf`
- `POST /api/send-alert`
- `GET /api/history/{session_id}`
- `WS /ws/analysis/{session_id}`

## Multi-Language Support

The frontend supports English, Hindi, Marathi, Tamil, Telugu, Bengali, Gujarati, Kannada, Malayalam, Punjabi, and Urdu through `react-i18next`. The backend detects and translates supported languages through `langdetect` and `deep-translator`.

## Troubleshooting

- `DataNotFoundError`: a required official dataset is missing, empty, or incomplete. Populate the CSV/XLSX files from the listed official sources and rerun ingestion.
- Missing environment variable: copy `.env.example` to `.env` and fill the required keys.
- ChromaDB collection missing: run `python ingest_real_data.py` after datasets are populated.
- Voice transcription failure: install FFmpeg and verify microphone/browser permission.
- Twilio alert failure: verify account SID, auth token, sender numbers, and phone format.

## Data Sources

- NCRB, Government of India: `https://ncrb.gov.in`
- Indian Kanoon API: `https://api.indiankanoon.org`
- IndianBailJudgments-1200 public dataset: `https://github.com/SnehaDeshmukh28/IndianBailJudgments-1200` / `https://huggingface.co/datasets/SnehaDeshmukh/IndianBailJudgments-1200`
- Police stations: `https://data.gov.in`
- Legal sections and case CSVs must be populated only from verified official/legal sources.

## Legal Disclaimer

KANOON provides informational analysis only. It is not legal advice and does not replace consultation with a qualified advocate. For immediate danger, call 112 or the appropriate emergency helpline.
