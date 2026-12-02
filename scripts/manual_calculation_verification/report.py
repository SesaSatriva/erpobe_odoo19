import csv
import json
from collections import Counter, defaultdict
from pathlib import Path


def decimal_default(value):
    return str(value) if hasattr(value, "as_tuple") else value


def recaps(results, inventory):
    by_level = defaultdict(list)
    for row in results:
        by_level[row["level"]].append(row)

    level_table = {}
    for level, rows in by_level.items():
        counts = Counter(row["status"] for row in rows)
        checked = len(rows)
        matches = counts["MATCH"]
        compatible = checked - counts["NOT COMPARABLE"] - counts["MISSING"]
        agreement = (matches + counts["MINOR DIFFERENCE"]) / checked * 100 if checked else 0
        level_table[level] = {
            "checked": checked,
            **{status: counts[status] for status in (
                "MATCH", "MINOR DIFFERENCE", "MISMATCH",
                "NOT COMPARABLE", "MISSING",
            )},
            "agreement_percent": agreement,
        }

    inventory_by_name = {row["name"]: row for row in inventory}
    prodi_table = {}
    for prodi, inv in inventory_by_name.items():
        rows = [row for row in results if row["prodi"] == prodi]
        counts = Counter(row["status"] for row in rows)
        students = inv["students"]
        checked = len(rows)
        agree = counts["MATCH"] + counts["MINOR DIFFERENCE"]
        prodi_table[prodi] = {
            "students": students,
            "students_valid": len({row["mahasiswa_id"] for row in rows if row["status"] != "NOT COMPARABLE"}),
            "cpmk": sum(row["level"] == "CPMK" for row in rows),
            "mk": sum(row["level"] == "MK" for row in rows),
            "cpl": sum(row["level"] == "CPL" for row in rows),
            **{status: counts[status] for status in (
                "MATCH", "MINOR DIFFERENCE", "MISMATCH",
                "NOT COMPARABLE", "MISSING",
            )},
            "agreement_percent": agree / checked * 100 if checked else 0,
        }
    return level_table, prodi_table


def export(outputs):
    for level, rows in outputs.items():
        if level.startswith("_"):
            continue
        path = outputs["_directory"] / f"{level.lower()}_results.csv"
        with path.open("w", newline="", encoding="utf-8") as handle:
            fields = [
                "grade_id", "mahasiswa_id", "nim", "prodi", "mk", "cpmk",
                "cpl", "manual_value", "system_value", "difference",
                "status", "reason", "numerator", "denominator",
            ]
            writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
            writer.writeheader()
            for row in rows:
                writer.writerow({
                    key: str(value) if value is not None else ""
                    for key, value in row.items()
                })
