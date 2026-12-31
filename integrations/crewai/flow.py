"""Run the governed tool in a deterministic CrewAI Flow."""
import os
from uuid import uuid4
from pathlib import Path

os.environ.setdefault("OTEL_SDK_DISABLED", "true")
os.environ.setdefault("CREWAI_DISABLE_TELEMETRY", "true")

from crewai.flow.flow import Flow, listen, start
from holomathics_integrations.demo import run


class ReportFlow(Flow):
    @start()
    def request_reports(self):
        return run("crewai", Path(f"audit-{uuid4().hex}.jsonl"))

    @listen(request_reports)
    def summarize(self, report):
        return report["results"]


if __name__ == "__main__":
    print(ReportFlow().kickoff())
