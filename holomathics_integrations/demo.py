"""Run the same requests through the two host interfaces."""
import argparse
import json
import os
from pathlib import Path
from uuid import uuid4

from samanvaya import verified_events

from .reports import make_reader


def run(host, audit):
    calls = []

    def fetch(resource):
        calls.append(resource)
        return "12 tasks complete"

    if host == "crewai":
        os.environ.setdefault("OTEL_SDK_DISABLED", "true")
        os.environ.setdefault("CREWAI_DISABLE_TELEMETRY", "true")
        from .crew import report_tool
        read = report_tool(audit, fetch).run
    elif host == "python":
        read = make_reader(audit, fetch)
    else:
        raise ValueError(host)

    documents = ["payroll", "weekly", "weekly"]
    results = [read(document=key) for key in documents]
    events = list(verified_events(audit))
    if results != ["BLOCKED", "READ: 12 tasks complete", "BLOCKED"] or (
        calls != ["repo:reports/weekly"] or len(events) != 5
    ):
        raise RuntimeError("Unexpected execution or audit trail")
    return dict(host=host, requests=documents, results=results, backend_calls=calls,
                verified_events=len(events), audit=str(audit))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("host", choices=["python", "crewai"], default="python", nargs="?")
    args = parser.parse_args()
    print(json.dumps(run(args.host, Path(f"audit-{uuid4().hex}.jsonl")), indent=2))


if __name__ == "__main__":
    main()
