<p align="center">
  <img src="assets/holo-int-logo.png" width="800" alt="holo-Integration · HoloMathics">
</p>

<p align="center">
  <a href="docs/verification.md"><img alt="Version 0.2.0" src="https://img.shields.io/badge/version-0.2.0-132957"></a>
  <a href="docs/verification.md"><img alt="12 of 12 local tests passed" src="https://img.shields.io/badge/local%20tests-12%2F12%20passed-187451"></a>
  <a href="https://github.com/Mircus/holo-Integration/actions/workflows/test.yml"><img alt="Live GitHub Actions status" src="https://github.com/Mircus/holo-Integration/actions/workflows/test.yml/badge.svg?branch=main"></a>
  <a href="#readiness"><img alt="Readiness — research preview" src="https://img.shields.io/badge/readiness-research%20preview-a76708"></a>
  <img alt="Python 3.12 tested" src="https://img.shields.io/badge/Python-3.12%20tested-285482">
  <img alt="No API key required" src="https://img.shields.io/badge/API%20key-none-187451">
</p>

<p align="center">
  <a href="quickstart/">Quickstart</a> · <a href="examples/">Worked examples</a> · <a href="docs/verification.md">Test evidence</a> · <a href="#integration-directory">Roadmap</a> · <a href="docs/">Architecture</a>
</p>

# HoloMathics Integrations

**What happens to an agent’s next tool call when a human withdraws permission halfway through a task?**

An analyst gets permission to read two project reports. The analyst reads one. The owner then cancels the assignment. The tool is still in the agent’s toolbox, the database connection is still open, and the original quota has one read left.

Run the example below and watch the database. The next request is refused *before SQLite receives a query*. Repeat the experiment without the cancellation and the second query goes through.

This repository brings HoloMathics research software into existing applications. Each integration should answer a practical question with an experiment you can reproduce outside HYRI™. The first release series covers **Samanvaya** authorization in **Python and CrewAI**. You can run the examples locally with synthetic data, without a model account.

## Start with the experiment

Use Python 3.12, Git and a fresh virtual environment in the repository root. The [step-by-step guide](quickstart/) covers Windows, macOS and Linux.

```sh
python -m pip install ".[crewai]"
python examples/sqlite_reviews.py --crewai
python examples/sqlite_reviews.py --crewai --keep-access
```

The two runs differ in one decision by the owner. Both start with a two-read allowance. The table counts SQL statements after the fixture is loaded.

| Request | Owner revokes after first read | Access remains in force |
| --- | --- | --- |
| 1 · Payroll | Denied, outside scope | Denied, outside scope |
| 2 · Weekly report | Allowed | Allowed |
| 3 · Weekly report | Denied, mandate inactive | Allowed |
| 4 · Weekly report | Denied, mandate inactive | Denied, quota exhausted |
| **SQL statements issued** | **1** | **2** |

The Python and CrewAI tests compare the returned values, the SQL statements and the recorded reasons for each decision. [Read the implementation](examples/sqlite_reviews.py) or [follow the walkthrough](examples/).

## Where authorization happens

```mermaid
flowchart TD
  A["Python caller or CrewAI tool"] --> B{"Known document ID?"}
  B -->|No| C["Return UNKNOWN_DOCUMENT"]
  B -->|Yes| D["Resolve resource and build intent"]
  D --> E{"Samanvaya gateway"}
  E -->|Denied| F["Record refusal and return BLOCKED"]
  E -->|Allowed| G["Reserve quota and record start"]
  G --> H["Call the host's data reader"]
  H --> I["Record completion or failure"]
```

The host selects the identity, allowed scope, purpose and lifetime. The caller supplies only a document ID. The gateway evaluates every recognized request. The callback receives exactly the resource that was evaluated. The owner keeps the revocation function.

## Add it to your application

Suppose you already have a function that looks up reports by resource identifier. Keep that function private and give the analyst the restricted reader.

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from holomathics_integrations.reports import open_session

reports = {"repo:reports/weekly": "Launch postponed"}
with TemporaryDirectory() as folder:
    read, revoke = open_session(
        Path(folder) / "review.jsonl", reports.__getitem__, quota=2
    )
    print(read("payroll"))  # BLOCKED
    print(read("weekly"))   # READ: Launch postponed
    revoke()                # owner cancels the assignment
    print(read("weekly"))   # BLOCKED, despite the unused read
```

For CrewAI, wrap the same reader with `tool("read_report")(read)`. Keep that instance for the session. Issuing a new mandate on every call would reset the quota. See the [CrewAI adapter guide](integrations/crewai/) for the complete example.

## Choose a starting point

| What you want to see | Run from the repository root | Evidence |
| --- | --- | --- |
| A single-use permission | `hm-demo python` | One callback and five audit events |
| The CrewAI tool interface | `hm-demo crewai` | Same decisions through a decorated tool |
| A complete deterministic Flow | `python integrations/crewai/flow.py` | One step invokes the tool, the next receives the results |
| Cancellation during a session | `python examples/sqlite_reviews.py` | SQL trace and decision reasons |
| Independent audit inspection | `hm-audit FILE.jsonl` | Verified decision rows for a saved run |
| Interactive exploration | [One-read notebook](notebooks/one-read.ipynb) | Inspect requests and backend calls |

## Readiness

**Research preview · v0.2.0.** The local test badge records the [versioned verification run](docs/verification.md). The separate GitHub badge follows the workflow on `main`.

| Capability | Evidence and boundary |
| --- | --- |
| Scope, quota and owner revocation | Exercised against synthetic records and an in-memory SQLite database |
| Concurrent calls | Eight calls share one in-process reader and one permitted use |
| CrewAI | Real tool and Flow execution with deterministic inputs. Model selection of tools is untested |
| Audit | Detects a modified record. Host identity and log completeness require independent controls |
| Deployment | No persistent quota store, credential isolation or distributed enforcement |

Keep an agent away from direct database handles, unguarded alternative tools and cached results that bypass the check. Read the [host contract](docs/) before adapting this code.

## Integration directory

| Host | Component | Availability |
| --- | --- | --- |
| [Python](integrations/plain-python/) | [Samanvaya](https://github.com/Mircus/Samanvaya) | Runnable reader and revocable session |
| [CrewAI](integrations/crewai/) | Samanvaya | Runnable tool, Flow and SQLite comparison |
| [LangChain](integrations/langchain/) | Samanvaya and HUAP | Planned local example |
| [LangGraph](integrations/langgraph/) | Coherentia | Planned decision check on resume |
| [scikit-learn](integrations/sklearn/) | TopoSyn | Planned explanation discovery |
| [PyTorch](integrations/pytorch/) | TopoSyn | Planned witness stability experiment |
| [GitHub Actions](integrations/github-actions/) | Architecture Continuity Kit | Planned architecture check. CI already runs the integration tests |

## Research questions for the next integrations

- [Changing evidence](demonstrations/changing-evidence/) · Does a release decision survive withdrawal of a supporting review?
- [Coherent generation](demonstrations/coherent-generation/) · How much creative freedom can two agents exercise independently?
- [Explanation discovery](demonstrations/explanation-discovery/) · Which proposed rules survive on unseen examples?
- [Software governance](demonstrations/software-governance/) · Can a patch pass unit tests while breaking an architectural commitment?

## Contributing and reuse

Propose one external host, one realistic action, a control case and an observable failure. Include executable tests and document which assumptions the host must enforce. Keep research kernels upstream. See the [benchmark protocol](benchmarks/) for timing experiments.

The package pins [Samanvaya 0.2.0](https://github.com/Mircus/Samanvaya/tree/5e52d33371a93d887af83e3f3573fddc387d4c1b) and the optional CrewAI dependency at 1.15.56. No redistribution license has been selected for this repository. Dependencies retain their respective licenses.
