# Python callable

Install the base project and run this in a writable directory.

```python
from holomathics_integrations.reports import make_reader

reports = {"repo:reports/weekly": "12 tasks complete"}
read = make_reader("example.jsonl", reports.__getitem__)
print(read("payroll"))
print(read("weekly"))
print(read("weekly"))
```

Keep one reader for the session. Creating a new one issues a new mandate.
