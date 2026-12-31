import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import Mock

from samanvaya import verified_events, AuditIntegrityError
from holomathics_integrations.reports import make_reader
from holomathics_integrations.demo import run


class Reports(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.audit = Path(tmp.name) / "test.jsonl"

    def test_decisions(self):
        run("python", self.audit)
        records = list(verified_events(self.audit))
        self.assertEqual([e["kind"] for e in records],
                         ["constitutional_decision"] * 2 +
                         ["execution_started", "execution_finished", "constitutional_decision"])
        self.assertEqual([e["data"]["decision"]["verdict"] for e in records
                          if "decision" in e["data"]], ["DENY", "ALLOW", "DENY"])

    def test_invalid_id(self):
        fetch = Mock()
        self.assertEqual(make_reader(self.audit, fetch)("../weekly"), "UNKNOWN_DOCUMENT")
        fetch.assert_not_called()

    def test_backend_failure(self):
        reader = make_reader(self.audit, Mock(side_effect=OSError("private details")))
        self.assertEqual(reader("weekly"), "FAILED")
        self.assertEqual(reader("weekly"), "BLOCKED")

    def test_modified_log(self):
        run("python", self.audit)
        self.audit.write_text(self.audit.read_text().replace("weekly", "other"))
        with self.assertRaises(AuditIntegrityError):
            list(verified_events(self.audit))

    def test_crewai(self):
        if not os.getenv("HM_TEST_CREWAI"):
            self.skipTest("Set HM_TEST_CREWAI=1 for the optional framework")
        result = run("crewai", self.audit)
        self.assertEqual(result["backend_calls"], ["repo:reports/weekly"])
