"""QS-01..QS-04 reports, read straight from sql/queries/select_queries.sql.

Keeping sql/ as the single source of truth (NFR-03): the UI never duplicates
the scenario SQL, it parses the ``-- QS-xx:`` title and ``-- @query:`` name.
"""
import re
from pathlib import Path

_QS = re.compile(r"^--\s*(QS-\d+):\s*(.+)$")
_NAME = re.compile(r"^--\s*@query:\s*(\S+)")

REPORT_TITLES_TR = {
    "QS-01": "Kullanıcıların antrenman programları ve sıralı aktivite planları (4 tablolu JOIN)",
    "QS-02": "Kasım 2026 kullanıcı bazlı tamamlanan antrenman özeti (bileşik FK JOIN + GROUP BY)",
    "QS-03": "1000 kcal ve üzeri günlük kalori alım toplamları (GROUP BY + HAVING)",
    "QS-04": "Henüz egzersiz kaydı girilmemiş planlı program adımları (LEFT JOIN + IS NULL)",
}


def load_reports(sql_file: Path):
    reports, current, buf = [], {}, []
    for line in sql_file.read_text(encoding="utf-8").splitlines():
        if m := _QS.match(line):
            report_id = m.group(1)
            current = {
                "id": report_id,
                "title": REPORT_TITLES_TR.get(report_id, m.group(2).strip()),
            }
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
