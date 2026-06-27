"""
Route extension package.

Add new feature endpoints by creating modules in this package and using
the @register_route decorator from route_table:

    from route_table import register_route

    @register_route("GET", "/api/your-feature")
    def handler(http, params):
        # http is the AppHandler instance, params is parse_qs result
        http.send_json({"ok": True})

    @register_route("POST", "/api/your-feature/submit")
    def submit(http, body):
        # body is the already-parsed JSON dict
        http.send_json({"saved": True})

Importing this package (done by app.main()) imports each submodule
listed below, which triggers their @register_route decorators.

To add a new module:
  1. Create routes/<your_module>.py
  2. Add `from . import <your_module>` below
"""

from . import demo_ping  # noqa: F401
from . import system_ping  # noqa: F401
from . import report_submission_status  # noqa: F401
from . import staff_ranking
from . import funnel_heatmap
from . import quality_resolve  # noqa: F401  # noqa: F401
from . import inventory  # noqa: F401
from . import attendance  # noqa: F401  # V3
from . import wecom_auth  # noqa: F401  # V3
from . import auth  # noqa: F401
from . import legacy_session  # noqa: F401  # jr_session cookie  # /login + /auth/callback
from . import navigation  # noqa: F401  # console visible entries
from . import target_governance  # noqa: F401  # target month locks and audit
from . import targets  # noqa: F401  # campus monthly targets
from . import personal_targets  # noqa: F401
from . import target_import  # noqa: F401  # xlsx target template import/export
from . import staff_export  # noqa: F401  # HR staff review xlsx export
from . import salary  # noqa: F401  # monthly salary
from . import report_one  # noqa: F401  # single report fetch for backfill
from . import backfill_governance  # noqa: F401  # backfill progress & scan-range
from . import ops_alerts  # noqa: F401  # ops alerts preview/run
from . import report_status  # noqa: F401  # missing report status API
from . import campus_weekly  # noqa: F401  # campus weekly review
