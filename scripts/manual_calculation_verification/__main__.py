import argparse
import json
from collections import Counter
from pathlib import Path

try:
    from .db_reader import ReadOnlyDatabase, DataReader
    from .verify import verify_cpmk, verify_mk, verify_cpl
    from .report import recaps, export
except ImportError:
    from db_reader import ReadOnlyDatabase, DataReader
    from verify import verify_cpmk, verify_mk, verify_cpl
    from report import recaps, export


def parse_args():
    parser = argparse.ArgumentParser(
        description="Independent read-only verification using erpobe_final"
    )
    parser.add_argument("--database", default="erpobe_final")
    parser.add_argument(
        "--output",
        default="custom_module/erpobe/docs/testing/manual-calculation-results",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=True)

    database = ReadOnlyDatabase(database=args.database)
    try:
        reader = DataReader(database)
        inventory = reader.inventory()
        cpmk = verify_cpmk(reader)
        mk = verify_mk(reader)
        cpl = verify_cpl(reader)
        results = cpmk + mk + cpl

        level, prodi = recaps(results, inventory)
        export_payload = {
            "_directory": output,
            "cpmk": cpmk,
            "mk": mk,
            "cpl": cpl,
        }
        export(export_payload)

        report = {
            "database": args.database,
            "read_only": True,
            "inventory": inventory,
            "level_recap": level,
            "prodi_recap": prodi,
            "counts": dict(Counter(row["status"] for row in results)),
        }
        (output / "summary.json").write_text(
            json.dumps(report, indent=2, default=str),
            encoding="utf-8",
        )

        print(json.dumps(report, indent=2, default=str))
    finally:
        database.close()


if __name__ == "__main__":
    main()
