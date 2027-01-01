
<p align="center">
  <img src="assets/holo-Integration.png"
       alt="holo-Integration — HoloMathics"
       width="800">
</p>






# HoloMathics Integrations

**Can an agent read the weekly report without getting access to payroll?**

This repository shows how to add HoloMathics components to applications that run independently of HYRI™. The first example gives a CrewAI tool one hour and one permitted read. A Python application can enforce the same rule with the same function.

[Quickstart](quickstart/) · [CrewAI Flow](integrations/crewai/flow.py) · [Tests](tests/test_reports.py) · [Design and limits](docs/)

## Try the first integration

With Python 3.12 and Git installed, run these commands from the project root in a virtual environment.

```sh
python -m pip install ".[crewai]"
hm-demo crewai
python integrations/crewai/flow.py
```

Installation downloads CrewAI and a specific [Samanvaya revision](https://github.com/Mircus/Samanvaya/tree/5e52d33371a93d887af83e3f3573fddc387d4c1b). The example uses synthetic records and requires no API key or model inference. For a smaller installation, use `python -m pip install .` and `hm-demo python`.

| Request in order | Decision | Calls to the data source |
| --- | --- | --- |
| Payroll | Outside the mandate | 0 |
| Weekly report | Allowed | 1 |
| Weekly report again | Quota exhausted | 0 |

Each run verifies the five events in a fresh JSONL audit file. If the source is called twice, the demonstration fails.

## Integration directory

| Host | Component | Status |
| --- | --- | --- |
| [Python](integrations/plain-python/) | Samanvaya | Runnable callable |
| [CrewAI](integrations/crewai/) | Samanvaya | Runnable tool and Flow |
| [LangChain](integrations/langchain/) | Samanvaya and HUAP | Planned here |
| [LangGraph](integrations/langgraph/) | Coherentia | Planned |
| [scikit-learn](integrations/sklearn/) | TopoSyn | Planned |
| [PyTorch](integrations/pytorch/) | TopoSyn | Planned |
| [GitHub Actions](integrations/github-actions/) | Architecture Continuity Kit | Planned governance example |

## Demonstrations

Start with [the governed agent tool](demonstrations/governed-agent/). Four design briefs describe the next experiments.

- [Changing evidence](demonstrations/changing-evidence/)
- [Coherent generation](demonstrations/coherent-generation/)
- [Explanation discovery](demonstrations/explanation-discovery/)
- [Software governance](demonstrations/software-governance/)

See the [measurement protocol](benchmarks/) and [notebook](notebooks/). Contributions should include a working host invocation, a failure case and a test of visible effects. Leave the component implementation upstream.

## Scope and reuse

Research preview 0.1.0. The host supplies identity and controls the data source. A process with direct access to that source can bypass the example. No redistribution license has been selected for this repository. Dependencies retain their respective licenses.
