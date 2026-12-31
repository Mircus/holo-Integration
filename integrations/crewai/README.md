# CrewAI with Samanvaya

Run `python integrations/crewai/flow.py` from the root after the [quickstart](../../quickstart/). The Flow invokes a decorated CrewAI tool deterministically. A second step receives the verified results.

To use the same tool in an existing crew, create it once for the session and supply it in the analyst's tools list.

```python
from holomathics_integrations.crew import report_tool

reports = {"repo:reports/weekly": "12 tasks complete"}
reader = report_tool("crew.jsonl", reports.__getitem__)
tools = [reader]
print(reader.run(document="weekly"))
```

Disable crew-level result caching when authorization must be reevaluated for every request. Keep the raw fetch function out of the tools list. A model-driven agent loop and distributed quotas remain untested.
