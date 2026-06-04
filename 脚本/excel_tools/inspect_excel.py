#!/usr/bin/env python3
from __future__ import annotations

import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys


def load_openpyxl():
    try:
        from openpyxl import load_workbook

        return load_workbook
    except ModuleNotFoundError as exc:
        if exc.name != "openpyxl":
            raise

    current = Path(sys.executable).resolve()
    for candidate in ("python3.13", "python3.12", "python3.11", "python3.10", "python3.9"):
        path = shutil.which(candidate)
        if not path or Path(path).resolve() == current:
            continue
        probe = subprocess.run(
            [path, "-c", "import openpyxl"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=False,
        )
        if probe.returncode == 0:
            os.execv(path, [path, *sys.argv])

    raise SystemExit(
        "ERROR: openpyxl is not installed for the current Python, and no alternate "
        "python3.x with openpyxl was found."
    )


def clean(value: object) -> str:
    if value is None:
        return ""
    return str(value).replace("\n", " / ").strip()


def inspect(path: Path, rows: int, cols: int) -> None:
    load_workbook = load_openpyxl()
    wb = load_workbook(path, read_only=True, data_only=True)
    print(f"FILE: {path}")
    print(f"SHEETS: {', '.join(wb.sheetnames)}")
    for sheet_name in wb.sheetnames:
        ws = wb[sheet_name]
        print(f"\n## {sheet_name}")
        for row in ws.iter_rows(min_row=1, max_row=rows, values_only=True):
            values = [clean(v) for v in row[:cols]]
            while values and values[-1] == "":
                values.pop()
            if values:
                print(" | ".join(values))


def main() -> None:
    parser = argparse.ArgumentParser(description="Inspect Excel workbook sheets and leading rows.")
    parser.add_argument("file", type=Path)
    parser.add_argument("--rows", type=int, default=8)
    parser.add_argument("--cols", type=int, default=12)
    args = parser.parse_args()
    inspect(args.file, args.rows, args.cols)


if __name__ == "__main__":
    main()
