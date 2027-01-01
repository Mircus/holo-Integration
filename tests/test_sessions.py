import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, skipUnless
from unittest.mock import Mock

from examples.sqlite_reviews import exercise
from holomathics_integrations.inspect_log import decisions
from holomathics_integrations.reports import open_session


class Sessions(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "review.jsonl"

    def test_revoke_before_use(self):
        fetch = Mock()
        read, revoke = open_session(self.path, fetch)
        revoke()
        self.assertEqual(read("weekly"), "BLOCKED")
        fetch.assert_not_called()
        self.assertEqual(decisions(self.path)[0][-1], "mandate_inactive")

    def test_invalid_quotas(self):
        for value in [0, -1, True, 1.5, "1"]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                open_session(self.path, Mock(), quota=value)

    def test_concurrent_requests_share_quota(self):
        fetch = Mock(return_value="ok")
        read, _ = open_session(self.path, fetch)
        with ThreadPoolExecutor(4) as pool:
            results = list(pool.map(read, ["weekly"] * 8))
        self.assertEqual(results.count("READ: ok"), 1)
        self.assertEqual(results.count("BLOCKED"), 7)
        fetch.assert_called_once_with("repo:reports/weekly")
        self.assertEqual(len(decisions(self.path)), 8)

    def test_audit_omits_report_body(self):
        read, _ = open_session(self.path, lambda _: "SYNTHETIC_CONTENT")
        self.assertEqual(read("weekly"), "READ: SYNTHETIC_CONTENT")
        self.assertNotIn("SYNTHETIC_CONTENT", self.path.read_text())

    def test_sqlite_revocation(self):
        results, queries, rows = exercise(self.path)
        self.assertEqual(results, ["BLOCKED", "READ: Launch postponed", "BLOCKED", "BLOCKED"])
        self.assertEqual(len(queries), 1)
        self.assertIn("repo:reports/weekly", queries[0])
        self.assertEqual(rows[-1][-1], "mandate_inactive")

    def test_sqlite_quota(self):
        _, queries, rows = exercise(self.path, revoke_early=False)
        self.assertEqual(len(queries), 2)
        self.assertTrue(all("repo:reports/weekly" in q for q in queries))
        self.assertEqual(rows[-1][-1], "mandate_quota_exhausted")

    @skipUnless(os.getenv("HM_TEST_CREWAI"), "CrewAI optional")
    def test_crewai_matches_python(self):
        for early in (True, False):
            with self.subTest(revoke=early):
                path = self.path.parent
                expected = exercise(path / f"python-{early}", revoke_early=early)
                actual = exercise(path / f"crew-{early}", revoke_early=early, crew=True)
                self.assertEqual(actual, expected)
