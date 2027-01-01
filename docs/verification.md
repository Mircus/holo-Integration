# Verification record · 0.2.0

Local Linux run with Python 3.12.16, Samanvaya 0.2.0 and CrewAI 1.15.56. The local badge records this release snapshot. GitHub Actions reports independently on the default branch.

| Test group | Checks | Passed |
| --- | --- | --- |
| [Original suite](../tests/test_reports.py) | Decision order, invalid ID, backend failure, modified log, CrewAI tool | 5 |
| [Session controls](../tests/test_sessions.py) | Revocation before use, quota validation, concurrent use, report body absent from audit | 4 |
| [SQLite](../tests/test_sessions.py) | Early revocation, quota exhaustion, cross-host comparison in both modes | 3 |

The concurrent test shares one in-process reader across eight requests in four worker threads. Exactly one reaches the callback. The SQLite tests inspect statements after fixture setup. The deterministic CrewAI Flow is an additional smoke check outside the 12 tests.

Follow the [quickstart](../quickstart/) to reproduce the checks. The test environment installed Samanvaya from source modules obtained at the pinned GitHub revision. The direct Git download, Windows commands and hosted CI were not exercised locally. The run covers synthetic data with host-supplied identities and no language model.
