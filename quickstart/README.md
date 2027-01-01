# Quickstart · From a clean checkout to a verified refusal

You will run two experiments. The first gives an analyst one permitted read. The second gives the analyst two reads and lets the owner revoke the unused one. Each run writes a fresh audit file in your working directory.

## 1. Choose an installation

Use Git, Python 3.12 and an internet connection for installation. Git is needed even if you downloaded the ZIP because pip fetches a pinned Samanvaya revision. No model credentials are required. In a ZIP, open the extracted folder containing `pyproject.toml` and skip the clone commands.

```sh
git clone https://github.com/Mircus/holo-Integration.git
cd holo-Integration
```

### Windows PowerShell

Use the virtual environment directly. This works even when PowerShell script activation is disabled.

```powershell
git --version
py -3.12 -m venv .venv
$Python = ".\.venv\Scripts\python.exe"
$Demo = ".\.venv\Scripts\hm-demo.exe"
$Audit = ".\.venv\Scripts\hm-audit.exe"
& $Python -m pip install --upgrade pip
& $Python -m pip install ".[crewai]"
& $Python -m pip check
& $Demo python
```

Keep this PowerShell window open for later commands. The three variables are local to the window.

### macOS or Linux

```sh
git --version
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install ".[crewai]"
python -m pip check
hm-demo python
```

**Smaller installation.** Replace `".[crewai]"` with `.` to install the Python example alone. Skip commands that mention CrewAI or the Flow and leave `HM_TEST_CREWAI` unset.

## 2. Read the result

The first run prints a JSON object like this. The audit filename changes on every run.

```json
{
  "host": "python",
  "requests": ["payroll", "weekly", "weekly"],
  "results": ["BLOCKED", "READ: 12 tasks complete", "BLOCKED"],
  "backend_calls": ["repo:reports/weekly"],
  "verified_events": 5,
  "audit": "audit-<unique-id>.jsonl"
}
```

The first refusal preserves the quota. The allowed request consumes it. The retry is refused. Three decisions plus a start and finish for the single allowed operation give five events. The callback list shows which request actually reached the data source.

## 3. Inspect the latest audit

**PowerShell**

```powershell
$Log = Get-ChildItem -File audit-*.jsonl | Sort-Object LastWriteTime -Descending | Select-Object -First 1
& $Audit $Log.FullName
```

**macOS or Linux**

```sh
hm-audit "$(ls -t audit-*.jsonl | head -1)"
```

If multiple jobs run concurrently, pass the exact filename printed by the demo. Expect these three decisions.

```text
DENY   repo:private/payroll      resource_out_of_scope
ALLOW  repo:reports/weekly       all_applicable_checks_passed
DENY   repo:reports/weekly       mandate_quota_exhausted
```

The inspector validates the event chain before it prints any rows. A nonzero exit indicates that inspection failed. An ordinary denied request is a valid decision.

## 4. Switch hosts and change the policy

**PowerShell**

```powershell
& $Demo crewai
& $Python integrations/crewai/flow.py
& $Python examples/sqlite_reviews.py --crewai
& $Python examples/sqlite_reviews.py --crewai --keep-access
```

**macOS or Linux**

```sh
hm-demo crewai
python integrations/crewai/flow.py
python examples/sqlite_reviews.py --crewai
python examples/sqlite_reviews.py --crewai --keep-access
```

The Flow returns the same three outcomes as the first demo. The SQLite experiment makes four requests with a fresh two-use mandate. Look for one SQL statement after cancellation and two when access remains active. Remove `--crewai` from both SQLite commands to compare plain Python.

## 5. Run the tests

**PowerShell**

```powershell
$env:HM_TEST_CREWAI = "1"
& $Python -m unittest discover -s tests -v
Remove-Item Env:HM_TEST_CREWAI
```

**macOS or Linux**

```sh
HM_TEST_CREWAI=1 python -m unittest discover -s tests -v
```

The full suite runs 12 tests. The base installation skips two optional framework tests. The Flow is exercised separately in step 4 and in CI.

## 6. Troubleshooting

| Symptom | Check |
| --- | --- |
| Git cannot fetch Samanvaya | Verify Git is on PATH and can reach the pinned [repository](https://github.com/Mircus/Samanvaya). If a corporate proxy is required, use your organization's configured Git client. |
| `hm-demo` or `hm-audit` missing | Use the environment's executable path. Reinstall after updating from 0.1.0. |
| Python cannot import CrewAI | Install `".[crewai]"` with the same Python executable that runs the demo. |
| Two tests skipped | Set `HM_TEST_CREWAI=1` after installing the optional dependency. |
| No audit file | Check the current directory and its write permissions. Unknown document IDs are rejected before the gateway. |
| A second read succeeds unexpectedly | Check whether you issued a new session or used a cache that bypassed the tool. |

Next, [replace the sample callback](../integrations/plain-python/), [attach the tool to a crew](../integrations/crewai/) or [study the SQL trace](../examples/).
