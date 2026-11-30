"""QS-01..QS-04 reports, read straight from sql/queries/select_queries.sql.

Keeping sql/ as the single source of truth (NFR-03): the UI never duplicates
the scenario SQL, it parses the ``-- QS-xx:`` title and ``-- @query:`` name.
"""
import re
from pathlib import Path

_QS = re.compile(r"^--\s*(QS-\d+):\s*(.+)$")
_NAME = re.compile(r"^--\s*@query:\s*(\S+)")


def load_reports(sql_file: Path):
    reports, current, buf = [], {}, []
    for line in sql_file.read_text(encoding="utf-8").splitlines():
        if m := _QS.match(line):
            current = {"id": m.group(1), "title": m.group(2).strip()}
            continue
        if m := _NAME.match(line):
            current["name"] = m.group(1)
            continue
        if line.lstrip().startswith("--") or (not line.strip() and not buf):
            continue
        buf.append(line)
        if line.rstrip().endswith(";"):
            if current.get("id"):
                current["sql"] = "\n".join(buf).strip().rstrip(";")
                reports.append(current)
            current, buf = {}, []
    return reports
