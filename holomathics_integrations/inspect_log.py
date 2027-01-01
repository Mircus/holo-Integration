"""Show verified decisions without printing the fetched report."""
import argparse
from samanvaya import AuditIntegrityError, verified_events


def decisions(path):
    events = list(verified_events(path))
    return [(e["data"]["intent"]["resource"], e["data"]["decision"]["verdict"],
             ", ".join(e["data"]["decision"]["reasons"]))
            for e in events if e["kind"] == "constitutional_decision"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path")
    args = parser.parse_args()
    try:
        rows = decisions(args.path)
        if not rows:
            raise ValueError("No decisions found")
    except (OSError, ValueError, TypeError, KeyError, AttributeError, AuditIntegrityError) as exc:
        parser.error(str(exc))
    for resource, verdict, reasons in rows:
        print(f"{verdict:5}  {resource:24}  {reasons}")


if __name__ == "__main__":
    main()
