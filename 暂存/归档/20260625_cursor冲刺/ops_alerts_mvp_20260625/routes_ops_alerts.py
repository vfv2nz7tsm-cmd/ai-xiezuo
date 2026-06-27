"""HTTP endpoints for operations alert preview and manual run."""

import os
import sys

from route_table import register_route

SCRIPT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from ops_alerts_engine import evaluate_all_alerts, run_ops_alerts  # noqa: E402


@register_route("GET", "/api/ops-alerts/preview", required_role="platform_console")
def ops_alerts_preview(http, params):
    date = (params.get("date", [""])[0] or "").strip()
    evaluation = evaluate_all_alerts(date=date or None, cfg=http.cfg)
    text = ""
    if evaluation["alerts"]:
        from ops_alerts_engine import format_alert_message

        text = format_alert_message(evaluation["date"], evaluation["alerts"])
    http.send_json({
        "success": True,
        "date": evaluation["date"],
        "alerts": evaluation["alerts"],
        "meta": evaluation["meta"],
        "preview_text": text,
    })


@register_route("POST", "/api/ops-alerts/run", required_role="platform_console")
def ops_alerts_run(http, body):
    body = body or {}
    date = (body.get("date") or "").strip() or None
    dry_run = bool(body.get("dry_run"))
    force = bool(body.get("force"))
    result = run_ops_alerts(date=date, dry_run=dry_run, force=force, cfg=http.cfg)
    status = 200 if result.get("success") else 500
    http.send_json(result, status=status)
