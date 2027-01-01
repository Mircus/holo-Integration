"""Host policy for the example. Only the document ID comes from the caller."""
from datetime import timedelta
from uuid import uuid4

from samanvaya import (
    ActionIntent, AuditLog, ConstitutionConfig, ConstitutionalGateway,
    ConstitutionalPolicy, Effect, Mandate, MandateBook,
)
from samanvaya.models import utcnow

_RESOURCES = {"weekly": "repo:reports/weekly", "payroll": "repo:private/payroll"}


def open_session(audit_path, fetch, *, quota=1):
    """Build one session. fetch receives exactly the authorized resource."""
    if type(quota) is not int or quota < 1:
        raise ValueError("quota must be a positive integer")
    owners = ("human:owner",)
    mandates = MandateBook(root_issuers=owners)
    mandates.issue(Mandate(
        mandate_id="report-access", issuer=owners[0], holder="agent:analyst",
        actions=("read",), resource_scopes=("repo:reports",),
        purposes=("research",), allowed_effects=(Effect.READ,),
        expires_at=utcnow() + timedelta(hours=1), max_uses=quota,
    ))
    gateway = ConstitutionalGateway(
        ConstitutionalPolicy(mandates, ConstitutionConfig(owners)),
        AuditLog(str(audit_path)),
    )

    def read_report(document: str) -> str:
        """Read one report by document ID (weekly or payroll)."""
        if document not in _RESOURCES:
            return "UNKNOWN_DOCUMENT"
        resource = _RESOURCES[document]
        intent = ActionIntent(str(uuid4()), "agent:analyst", "report-access",
                              "read", resource, "research", Effect.READ)
        receipt = gateway.execute(intent, lambda: fetch(resource))
        if not receipt.executed:
            return "BLOCKED"
        if receipt.outcome != "completed":
            return "FAILED"
        return f"READ: {receipt.result}"

    def revoke():
        """Host only. Never expose this control to the report tool."""
        mandates.revoke("report-access", by=owners[0])

    return read_report, revoke


def make_reader(audit_path, fetch):
    """Original single-read convenience interface."""
    return open_session(audit_path, fetch)[0]
