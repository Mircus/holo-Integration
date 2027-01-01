# CrewAI · Add a governed tool

Install the [CrewAI extra](../../quickstart/). These examples use the installed CrewAI tool API directly. Deterministic requests let you inspect authorization separately from a language model's choice of tools.

## 1. Give an analyst one read

```python
from tempfile import TemporaryDirectory
from pathlib import Path
from holomathics_integrations.crew import report_tool

with TemporaryDirectory() as folder:
    data = {"repo:reports/weekly": "12 tasks complete"}
    reader = report_tool(Path(folder) / "crew.jsonl", data.__getitem__)
    for key in ("payroll", "weekly", "weekly"):
        print(reader.run(document=key))
```

Expect BLOCKED, READ: 12 tasks complete, BLOCKED. A call to `data.__getitem__` for payroll would fail because this dictionary has no payroll key. The first BLOCKED therefore differs from a backend failure.

## 2. Keep the revocation control with the owner

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from crewai.tools import tool
from holomathics_integrations.reports import open_session
from holomathics_integrations.inspect_log import decisions

with TemporaryDirectory() as folder:
    audit = Path(folder) / "session.jsonl"
    read, revoke = open_session(audit, lambda key: "Launch postponed", quota=2)
    reader = tool("read_report")(read)
    print(reader.run(document="weekly"))
    revoke()
    print(reader.run(document="weekly"))
    print(decisions(audit)[-1])
```

The second call reports BLOCKED and the audit shows `mandate_inactive`. To adapt an existing analyst, pass `tools=[reader]` at construction time and keep the session and audit directory alive throughout the task. Expose neither the callback nor the owner control to the agent. Disable any cache that would return a prior report without rechecking the mandate.

## 3. Run the Flow

```sh
python integrations/crewai/flow.py
```

[ReportFlow](flow.py) starts with three requests. The first step verifies the callback count and audit. Its listener receives the report and returns the ordered results. This runs a real Flow without a paid model or an autonomous agent choosing tools.

For a database-backed comparison, run the [SQLite experiment](../../examples/). Model-driven delegation, cross-process state and framework caching need separate evaluation.
