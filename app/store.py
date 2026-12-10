"""
store.py — the "Foundry dataset layer" in miniature.

WHAT: Loads the sample CSV datasets + ontology.json + datasets.json into memory.
HOW:  query(dataset_id, filters) does an equality filter only. No SQL, no joins
      in the store — joins (ontology traversal) happen in graph.py by chaining
      filtered queries, exactly like traversing Foundry Links.
"""
from __future__ import annotations
import csv, json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"


def _read_csv(name: str) -> list[dict]:
    with open(DATA / name, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    # numeric-looking values -> int/float so comparisons (on_hand < reorder_point) work
    for r in rows:
        for k, v in r.items():
            try:
                r[k] = int(v)
            except (ValueError, TypeError):
                try:
                    r[k] = float(v)
                except (ValueError, TypeError):
                    pass
    return rows


class FoundryStore:
    def __init__(self):
        self.ontology = json.loads((DATA / "ontology.json").read_text())
        self.datasets = {d["dataset_id"]: d for d in json.loads((DATA / "datasets.json").read_text())}
        self.tables = {d["dataset_id"]: _read_csv(d["source_file"]) for d in self.datasets.values()}
        self.objects = {o["object_type"]: o for o in self.ontology["objects"]}

    # --- ontology -------------------------------------------------------
    def list_objects(self) -> list[dict]:
        return self.ontology["objects"]

    def get_object(self, object_type: str) -> dict | None:
        return self.objects.get(object_type)

    def traverse_links(self, from_object: str) -> list[dict]:
        return [l for l in self.ontology["links"] if l["from"] == from_object]

    # --- datasets -------------------------------------------------------
    def list_datasets(self) -> list[dict]:
        return [dict(d, record_count=len(self.tables[d["dataset_id"]])) for d in self.datasets.values()]

    def get_dataset(self, dataset_id: str) -> dict | None:
        d = self.datasets.get(dataset_id)
        return dict(d, record_count=len(self.tables[dataset_id])) if d else None

    def query(self, dataset_id: str, filters: dict | None = None, limit: int = 50) -> list[dict]:
        """READ-ONLY equality-filter query. This is the only data access path."""
        rows = self.tables.get(dataset_id, [])
        rows = [r for r in rows if all(str(r.get(k)) == str(v) for k, v in (filters or {}).items())]
        return [dict(r) for r in rows[:limit]]


# one shared instance (sample world is tiny; a real Foundry would call APIs)
STORE = FoundryStore()
