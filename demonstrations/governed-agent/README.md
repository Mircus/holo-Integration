# One read for the analyst

[Compare the same reader with live revocation and a SQLite backend](../../examples/)

Run `hm-demo crewai` after the [quickstart](../../quickstart/). Compare the three decisions and the single backend call with `hm-demo python`. The first refusal leaves the quota intact. The second refusal demonstrates that the allowed read consumed it.

For a controlled variation, change the default quota in open_session to 2 in a development checkout, reinstall and rerun. The demo should fail its original check because the backend now receives two calls. Restore the original quota before running the suite.
