"""Keep CrewAI optional for applications using the plain callable."""
from crewai.tools import tool

from .reports import make_reader


def report_tool(audit_path, fetch):
    """Create one CrewAI tool per mandate session."""
    return tool("read_report")(make_reader(audit_path, fetch))
