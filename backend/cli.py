from __future__ import annotations

import json

import click
from rich.console import Console
from rich.table import Table

from data_loader import DataLoader
from location_engine import LocationEngine
from rag_pipeline import KanoonRAGPipeline
from schemas import AnalyzeRequest

console = Console()


@click.group()
def kanoon():
    pass


@kanoon.command()
@click.argument("description")
@click.option("--lang", default="en")
@click.option("--location", default=None)
@click.option("--json", "output_json", is_flag=True)
@click.option("--output", default=None)
def analyze(description, lang, location, output_json, output):
    with console.status("Analyzing with KANOON..."):
        result = KanoonRAGPipeline().analyze_crime(AnalyzeRequest(description=description, language=lang))
    content = result.model_dump_json(indent=2)
    if output:
        with open(output, "w", encoding="utf-8") as handle:
            handle.write(content)
    if output_json:
        console.print(content)
    else:
        table = Table(title="KANOON Analysis")
        table.add_column("Field")
        table.add_column("Value")
        table.add_row("Crime type", result.crime_type)
        table.add_row("Severity", result.severity)
        table.add_row("Confidence", f"{result.confidence:.2f}")
        table.add_row("IPC / Act sections", ", ".join(result.ipc_sections))
        console.print(table)


@kanoon.command()
@click.option("--crime-type", required=True)
@click.option("--state", default=None)
@click.option("--year", default=None, type=int)
def search(crime_type, state, year):
    df = DataLoader().load_ncrb_data("./datasets/ncrb")
    df = df[df["crime_type"].str.contains(crime_type, case=False, na=False)]
    if state:
        df = df[df["state"].str.lower() == state.lower()]
    if year:
        df = df[df["year"] == year]
    console.print(df.head(50).to_string(index=False))


@kanoon.command()
@click.option("--section", required=True)
def ipc(section):
    df = DataLoader().load_ipc_sections("./datasets/ipc/ipc_sections.csv")
    console.print(df[df["section_number"].astype(str) == str(section)].to_string(index=False))


@kanoon.command()
@click.option("--state", required=True)
@click.option("--year", default=None, type=int)
def stats(state, year):
    df = DataLoader().load_ncrb_data("./datasets/ncrb")
    df = df[df["state"].str.lower() == state.lower()]
    if year:
        df = df[df["year"] == year]
    console.print(df.groupby("crime_type")["cases_registered"].sum().sort_values(ascending=False).to_string())


@kanoon.command()
@click.option("--query", required=True)
@click.option("--limit", default=10)
def cases(query, limit):
    from case_database import IndianKanoonCaseImporter
    from config import INDIAN_KANOON_API_KEY, settings
    settings.require_indian_kanoon()
    rows = __import__("asyncio").run(IndianKanoonCaseImporter(INDIAN_KANOON_API_KEY).harvest(limit, pages_per_query=3))
    console.print(json.dumps(rows[:limit], indent=2))


@kanoon.command("import-cases")
@click.option("--target", default=1500, show_default=True)
def import_cases(target):
    from case_database import import_indian_kanoon
    import_indian_kanoon.callback(target=target, output=None, pages_per_query=30)


@kanoon.command()
@click.option("--lat", required=True, type=float)
@click.option("--lng", required=True, type=float)
def nearby(lat, lng):
    console.print(json.dumps(LocationEngine().find_nearest_stations(lat, lng), indent=2))


@kanoon.command()
@click.option("--session-id", required=True)
def history(session_id):
    from session_manager import SessionManager
    console.print(json.dumps(SessionManager().history(session_id), indent=2))


@kanoon.command()
@click.option("--path", required=True)
def ingest(path):
    from ingest_real_data import main
    main()


@kanoon.command()
@click.option("--session-id", required=True)
@click.option("--format", default="pdf")
def export(session_id, format):
    from pdf_generator import PDFReportGenerator
    from session_manager import SessionManager
    if format != "pdf":
        raise click.ClickException("Only PDF export is supported.")
    analysis = SessionManager().last_analysis(session_id)
    with open(f"kanoon-{analysis.analysis_id}.pdf", "wb") as handle:
        handle.write(PDFReportGenerator().generate(analysis, "en"))


if __name__ == "__main__":
    kanoon()
