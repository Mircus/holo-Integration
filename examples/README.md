# Worked example · A review is cancelled mid-session

An analyst is reviewing a product launch. They can request two reads within one hour. A payroll row exists in the same database, outside the analyst’s scope. The experiment asks two questions. Does a refusal spend the quota? Does the next tool call respect an owner’s cancellation?

## Run the controlled comparison

After [installation](../quickstart/), run these from the repository root.

```sh
python examples/sqlite_reviews.py
python examples/sqlite_reviews.py --keep-access
python examples/sqlite_reviews.py --crewai
python examples/sqlite_reviews.py --crewai --keep-access
```

Each process uses a new in-memory database. The database disappears at exit. The verified audit remains on disk. No real employee data is used.

## Follow one run

| Step | Host action | Decision | Reads remaining |
| --- | --- | --- | --- |
| 1 | Request payroll | `resource_out_of_scope` | 2 |
| 2 | Request weekly report | `all_applicable_checks_passed` | 1 |
| 3 | Owner invokes `revoke()` | Host changes the mandate | 1 unused, inaccessible |
| 4 | Request weekly report again | `mandate_inactive` | 1 unused, inaccessible |
| 5 | Retry | `mandate_inactive` | 1 unused, inaccessible |

Without revocation, step 4 succeeds and step 5 returns `mandate_quota_exhausted`. Counting only the final refusal would miss this difference. The decision reasons preserve it.

## Inspect the database boundary

[The script](sqlite_reviews.py) registers a SQLite trace callback after table setup. It captures SQL statements that SQLite actually receives. The following excerpt is also useful in an interactive session opened at the repository root.

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from examples.sqlite_reviews import exercise

with TemporaryDirectory() as folder:
    for early in (True, False):
        audit = Path(folder) / f"review-{early}.jsonl"
        results, queries, rows = exercise(audit, revoke_early=early)
        print("Revoked early?", early)
        print("Database saw", queries)
        print("Last decision", rows[-1])
        assert len(queries) == (1 if early else 2)
        assert all("payroll" not in statement for statement in queries)
```

The test suite compares these three outputs across both hosts. The trace includes expanded query parameters, so keep this diagnostic confined to synthetic fixtures.

## Deliberately change the experiment

In a scratch copy of the script, move `revoke()` ahead of the first weekly read. Predict the number of SQL statements, then run it. The final guard should raise an error because it still expects one query. A zero-query trace shows that the new timing took effect. Restore the original script before running the suite.

Revocation here applies to future calls. It cannot recall a report already returned or cancel a query already underway.
