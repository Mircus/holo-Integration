"""Host policy for the example. Only the document ID comes from the caller."""
from datetime import timedelta
from uuid import uuid4

from samanvaya import (
    ActionIntent, AuditLog, ConstitutionConfig, ConstitutionalGateway,
    ConstitutionalPolicy, Effect, Mandate, MandateBook,
)
from samanvaya.models import utcnow

_RESOURCES = {"weekly": "repo:reports/weekly", "payroll": "repo:private/payroll"}


def make_reader(audit_path, fetch):
    """Build one session. fetch receives exactly the authorized resource."""
    owners = ("human:owner",)
    mandates = MandateBook(root_issuers=owners)
    mandates.issue(Mandate(
        mandate_id="one-read", issuer=owners[0], holder="agent:analyst",
        actions=("read",), resource_scopes=("repo:reports",),
        purposes=("research",), allowed_effects=(Effect.READ,),
        expires_at=utcnow() + timedelta(hours=1), max_uses=1,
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
        intent = ActionIntent(str(uuid4()), "agent:analyst", "one-read",
                              "read", resource, "research", Effect.READ)
        receipt = gateway.execute(intent, lambda: fetch(resource))
        if not receipt.executed:
            return "BLOCKED"
        if receipt.outcome != "completed":
            return "FAILED"
        return f"READ: {receipt.result}"

    return read_report
