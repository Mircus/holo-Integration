# Run the example locally

Use Git and Python 3.12. Open a terminal at the directory containing pyproject.toml.

## Windows PowerShell

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install ".[crewai]"
.\.venv\Scripts\hm-demo.exe crewai
.\.venv\Scripts\python.exe integrations/crewai/flow.py
$env:HM_TEST_CREWAI = "1"
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

## Linux and macOS

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install ".[crewai]"
hm-demo crewai
python integrations/crewai/flow.py
HM_TEST_CREWAI=1 python -m unittest discover -s tests -v
```

Expect BLOCKED, READ: 12 tasks complete, BLOCKED. Each new run creates a new mandate. Inspect audit-*.jsonl in the current directory. In the plain Python installation the optional CrewAI test skips unless explicitly requested.
