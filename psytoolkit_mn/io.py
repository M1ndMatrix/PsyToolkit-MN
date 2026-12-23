"""Read-only CSV input with strict structural validation."""
import csv
from pathlib import Path

from .core import number


def read_csv(path: str | Path) -> tuple[list[str], list[dict]]:
    with Path(path).open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f, strict=True)
        fields = reader.fieldnames
        if not fields or any(not x or not x.strip() for x in fields):
            raise ValueError("CSV requires nonempty column headers")
        if len(set(fields)) != len(fields):
            raise ValueError("Duplicate column headers")
        rows = []
        for row in reader:
            if None in row or any(v is None for v in row.values()):
                raise ValueError(f"Malformed CSV row {reader.line_num}")
            rows.append(row)
    if not rows:
        raise ValueError("CSV contains no data rows")
    return fields, rows


def numeric_columns(fields: list[str], rows: list[dict], names: list[str]) -> list[list]:
    if not names or len(set(names)) != len(names):
        raise ValueError("Select distinct column names")
    if any(name not in fields for name in names):
        raise ValueError("Selected column is not in CSV headers")
    result = []
    for name in names:
        values = []
        for i, row in enumerate(rows, 2):
            try:
                values.append(number(row[name]))
            except ValueError as exc:
                raise ValueError(f"Invalid numeric value in column {name!r}, data row {i - 1}") from exc
        result.append(values)
    return result


def validate_ids(fields: list[str], rows: list[dict], field: str) -> None:
    if field not in fields:
        raise ValueError("Participant code column is not in CSV headers")
    codes = [r[field].strip() for r in rows]
    if any(not code for code in codes):
        raise ValueError("Participant codes must not be blank")
    if len(set(codes)) != len(codes):
        raise ValueError("Participant codes must be unique for paired analysis")
