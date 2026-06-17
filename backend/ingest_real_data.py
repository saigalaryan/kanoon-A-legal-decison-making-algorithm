from __future__ import annotations

import json

from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn

from config import CASES_DATA_PATH, IPC_DATA_PATH, NCRB_DATA_PATH, MIN_CASES_IN_DATABASE
from data_loader import DataLoader
from vector_store import VectorStore

console = Console()


def main() -> None:
    loader = DataLoader()
    store = VectorStore()
    with Progress(SpinnerColumn(), TextColumn("{task.description}"), BarColumn(), TaskProgressColumn(), console=console) as progress:
        ipc_task = progress.add_task("Loading IPC / Act sections", total=1)
        ipc = loader.load_ipc_sections(IPC_DATA_PATH)
        progress.update(ipc_task, advance=1)

        case_task = progress.add_task(f"Loading at least {MIN_CASES_IN_DATABASE} case records", total=1)
        cases = loader.load_landmark_cases(CASES_DATA_PATH)
        progress.update(case_task, advance=1)

        ncrb_task = progress.add_task("Loading NCRB statistics", total=1)
        ncrb = loader.load_ncrb_data(NCRB_DATA_PATH)
        progress.update(ncrb_task, advance=1)

        ingest_ipc = progress.add_task("Embedding legal sections", total=len(ipc))
        store.upsert(
            "ipc_sections",
            ipc["section_number"].astype(str).tolist(),
            (ipc["title"] + "\n" + ipc["description"] + "\nPunishment: " + ipc["punishment"]).tolist(),
            ipc.to_dict("records"),
        )
        progress.update(ingest_ipc, completed=len(ipc))

        ingest_cases = progress.add_task("Embedding case records", total=len(cases))
        store.upsert(
            "cases",
            cases["case_id"].astype(str).tolist(),
            (cases["case_name"] + "\n" + cases["summary"] + "\n" + cases["significance"]).tolist(),
            cases.astype(str).to_dict("records"),
        )
        progress.update(ingest_cases, completed=len(cases))

        ncrb_docs = ncrb.apply(lambda row: json.dumps(row.to_dict(), ensure_ascii=False), axis=1).tolist()
        ncrb_ids = [f"ncrb-{i}" for i in range(len(ncrb_docs))]
        ingest_ncrb = progress.add_task("Embedding NCRB statistics", total=len(ncrb_docs))
        store.upsert("ncrb_stats", ncrb_ids, ncrb_docs, ncrb.astype(str).to_dict("records"))
        progress.update(ingest_ncrb, completed=len(ncrb_docs))

    console.print(f"[green]Ingested {len(ipc)} sections, {len(cases)} cases, {len(ncrb)} NCRB rows.[/green]")


if __name__ == "__main__":
    main()
