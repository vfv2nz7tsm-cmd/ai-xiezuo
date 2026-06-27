#!/usr/bin/env python3
"""CLI entry for systemd timer: evaluate ops alerts and push WeCom."""
import json
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, SCRIPT_DIR)

from ops_alerts_engine import run_ops_alerts  # noqa: E402


def main():
    import argparse

    parser = argparse.ArgumentParser(description="Run Jingrui ops alerts")
    parser.add_argument("--date", help="YYYY-MM-DD, default today")
    parser.add_argument("--dry-run", action="store_true", help="Evaluate only, no push")
    parser.add_argument("--force", action="store_true", help="Push even if already sent today")
    args = parser.parse_args()

    result = run_ops_alerts(date=args.date, dry_run=args.dry_run, force=args.force)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    sys.exit(0 if result.get("success") else 1)


if __name__ == "__main__":
    main()
