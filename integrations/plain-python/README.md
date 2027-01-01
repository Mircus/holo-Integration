# Python · Protect an existing reader

The minimum host contract is a callable taking a canonical resource ID and returning a report. The example below records every attempted lookup so that you can distinguish a blocked call from a failed lookup.

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from holomathics_integrations.reports import make_reader
from holomathics_integrations.inspect_log import decisions

calls = []
records = {"repo:reports/weekly": "12 tasks complete"}

def fetch(resource):
    calls.append(resource)
    return records[resource]

with TemporaryDirectory() as folder:
    audit = Path(folder) / "review.jsonl"
    read = make_reader(audit, fetch)
    for name in ("../weekly", "payroll", "weekly", "weekly"):
        print(name, read(name))
    print(calls)
    print(decisions(audit))
    assert calls == ["repo:reports/weekly"]
```

## Interpret the four outcomes

| Document | Result | What happened |
| --- | --- | --- |
| `../weekly` | UNKNOWN_DOCUMENT | The ID was absent from the fixed map. No policy event was created. |
| `payroll` | BLOCKED | The gateway evaluated a known ID and refused access. |
| `weekly` | READ: 12 tasks complete | The callback received the authorized resource. |
| `weekly` | BLOCKED | The session had spent its one allowed use. |

## What if the database fails?

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from holomathics_integrations.reports import make_reader

def unavailable(resource):
    raise OSError("Database offline")

with TemporaryDirectory() as folder:
    read = make_reader(Path(folder) / "failure.jsonl", unavailable)
    assert read("weekly") == "FAILED"
    assert read("weekly") == "BLOCKED"
```

The first attempt reserved a use before entering the callback. A failed operation spends that use. Returning FAILED keeps the backend exception out of the tool response. Review audit handling separately before using sensitive data.

## Replace the sample data

For a real integration, keep a single reader for the session and map document IDs to resources in trusted host code. Pass the checked resource directly to a parameterized lookup. Keep credentials and direct connection access outside the agent. See the [SQLite implementation](../../examples/sqlite_reviews.py) for a concrete binding.
