"""Check bilingual project figures. Optional: reconcile against public source snapshots."""
import argparse
import json
import re
from collections import Counter
from datetime import date
from pathlib import Path


def figures(text):
    return Counter(int(re.sub(r"[,.]", "", s))
                   for s in re.findall(r"(?<![\w.,])\d+(?:[.,]\d{3})*(?!\w)", text))


NUMBER = r"(\d+(?:[.,]\d{3})*)"
MONTHS = {
    "Português": "janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro".split(),
    "English": "january february march april may june july august september october november december".split(),
}
MEASURES = {
    "SignalPath": [("events", "eventos", "events"), ("rows", "linhas", "rows")],
    "AisleFlow": [("stores", "lojas", "stores"), ("products", "produtos", "products")],
    "Clearline": [("complaints", "reclamações", "complaints")],
    "MarginOps": [("sales_lines", "linhas de venda", "sales lines")],
}


def measures(name, sentence, heading):
    sentence = sentence.casefold()
    result = {}
    for key, pt, en in MEASURES.get(name, []):
        unit = pt if heading == "Português" else en
        m = re.search(NUMBER + r"\s+" + unit + r"\b", sentence)
        if not m:
            raise ValueError(f"{name} ({heading}): missing quantity with unit {unit!r}")
        result[key] = int(re.sub(r"[,.]", "", m.group(1)))
    if name == "Clearline":
        if heading == "Português":
            m = re.search(r"(\d{1,2}) a (\d{1,2}) de (\w+) de (\d{4})", sentence)
            if m:
                first, last, month, year = m.groups()
        else:
            m = re.search(r"(\w+) (\d{1,2}) to (\d{1,2}), (\d{4})", sentence)
            if m:
                month, first, last, year = m.groups()
        if not m or month not in MONTHS[heading]:
            raise ValueError(f"Clearline ({heading}): missing date range")
        month_number = MONTHS[heading].index(month) + 1
        result["date_from"] = date(int(year), month_number, int(first))
        result["date_to"] = date(int(year), month_number, int(last))
    return result


def featured(text, heading):
    marker = f"\n## {heading}\n"
    if marker not in text:
        raise ValueError(f"{heading}: missing section in the profile")
    content = text.split(marker, 1)[1].split("\n## ", 1)[0]
    rows = {}
    for line in content.splitlines():
        if not line.startswith("|"):
            continue
        cells = line.split("|")
        if len(cells) != 5:
            continue
        case = re.match(r"\s*\*\*([^*:]+):\*\*", cells[2])
        if case:
            name = case.group(1)
            if name in rows:
                raise ValueError(f"{heading}: repeated {name}")
            rows[name] = (figures(cells[2]), measures(name, cells[2], heading))
    if not rows:
        raise ValueError(f"{heading}: no featured cases in the profile")
    return rows


def reconcile(text, facts=None):
    pt, en = featured(text, "Português"), featured(text, "English")
    if pt != en:
        raise ValueError(f"Featured cases or figures differ: PT {dict(pt)}; EN {dict(en)}")
    for name, values in (facts or {}).items():
        if name not in pt or pt[name][1] != values:
            raise ValueError(f"{name}: README gives {pt.get(name)}, source gives {values}")
    return sorted(pt)


def from_snapshots(directory):
    try:
        import duckdb
    except ImportError as exc:
        raise SystemExit("--sources requires DuckDB in your analysis environment") from exc
    with duckdb.connect() as db:
        def scan(repo, name, sql):
            path = directory / repo / "public/data" / (name + ".parquet")
            return db.execute(f"SELECT {sql} FROM read_parquet(?)", [str(path)]).fetchone()
        events, rows = scan("signalpath-growth-intelligence", "mart_growth_sessions", "sum(events), count(*)")
        stores, products = scan("aisleflow-retail-planning", "mart_inventory_risk",
                                "count(distinct store), count(distinct product_id)")
        complaints, first, last = scan("clearline-service-intelligence", "mart_complaints",
                                       "count(distinct complaint_id), min(received_date), max(received_date)")
    margin = directory / "marginops-hex"
    manifest = json.loads((margin / "data/published/manifest.json").read_text())
    checks = json.loads((margin / "outputs/verification/source-checks.json").read_text())
    sales = manifest["tables"]["sales"]["rows"]
    if checks["status"] != "passed" or checks["checks"]["sales_source_rows"] != sales:
        raise ValueError("MarginOps manifest and independent source checks disagree")
    return {"SignalPath": {"events": events, "rows": rows}, "AisleFlow": {"stores": stores, "products": products},
            "Clearline": {"complaints": complaints, "date_from": first, "date_to": last},
            "MarginOps": {"sales_lines": sales}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sources", type=Path, help="Parent of the public project snapshots")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    evidence = from_snapshots(args.sources) if args.sources else None
    names = reconcile((root / "README.md").read_text(encoding="utf-8"), evidence)
    print(f"{'Source and PT/EN' if evidence else 'PT/EN'} checks passed: {', '.join(names)}.")
