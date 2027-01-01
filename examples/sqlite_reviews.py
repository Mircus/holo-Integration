"""Compare revocation with quota exhaustion against a real SQLite connection."""
import argparse
from contextlib import closing
from pathlib import Path
import sqlite3
from uuid import uuid4

from holomathics_integrations.inspect_log import decisions
from holomathics_integrations.reports import open_session


def exercise(path, *, revoke_early=True, crew=False):
    with closing(sqlite3.connect(":memory:")) as db:
        db.execute("CREATE TABLE reports (id TEXT PRIMARY KEY, body TEXT)")
        db.executemany("INSERT INTO reports VALUES (?, ?)", [
            ("repo:reports/weekly", "Launch postponed"),
            ("repo:private/payroll", "Restricted sample"),
        ])
        queries = []
        db.set_trace_callback(queries.append)

        def fetch(resource):
            row = db.execute("SELECT body FROM reports WHERE id = ?", (resource,)).fetchone()
            return row[0]

        read, revoke = open_session(path, fetch, quota=2)
        if crew:
            from crewai.tools import tool
            read = tool("read_report")(read).run

        results = [read(document="payroll"), read(document="weekly")]
        if revoke_early:
            revoke()
        results.extend(read(document="weekly") for _ in range(2))
        return results, queries, decisions(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--keep-access", action="store_true")
    parser.add_argument("--crewai", action="store_true")
    args = parser.parse_args()
    path = Path(f"audit-{uuid4().hex}.jsonl")
    results, queries, rows = exercise(path, revoke_early=not args.keep_access, crew=args.crewai)
    for result, (resource, verdict, reasons) in zip(results, rows, strict=True):
        print(f"{resource:24} {verdict:5} {reasons:32} {result}")
    print(f"SQL statements: {len(queries)} | Audit: {path}")
    if len(queries) != (2 if args.keep_access else 1) or any("payroll" in q for q in queries):
        raise RuntimeError("Unexpected database access")


if __name__ == "__main__":
    main()
