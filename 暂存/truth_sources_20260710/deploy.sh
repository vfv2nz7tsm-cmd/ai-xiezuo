#!/usr/bin/env bash
# 日报系统真源治理 · 生产部署脚本
set -euo pipefail

PATCH_DIR="$(cd "$(dirname "$0")" && pwd)"
REMOTE="root@81.70.174.77"
BASE="/opt/jingrui-daily-v2"
STAMP="$(date +%Y%m%d_%H%M%S)"

echo "=== [1/7] 生产双库预备份 + quick_check ==="
ssh "$REMOTE" "bash -s" <<REMOTE_PRE
set -euo pipefail
BASE="$BASE"
STAMP="$STAMP"
mkdir -p "\$BASE/backups/truth_sources_\$STAMP"
sqlite3 "\$BASE/data/reports.sqlite3" ".backup '\$BASE/backups/truth_sources_\$STAMP/reports.sqlite3'"
sqlite3 "\$BASE/jingrui.db" ".backup '\$BASE/backups/truth_sources_\$STAMP/jingrui.db'"
sqlite3 "\$BASE/backups/truth_sources_\$STAMP/reports.sqlite3" 'PRAGMA quick_check;' | grep -qx ok
sqlite3 "\$BASE/backups/truth_sources_\$STAMP/jingrui.db" 'PRAGMA quick_check;' | grep -qx ok
cp -a "\$BASE/app.py" "\$BASE/app.py.bak.truth_sources_\$STAMP"
cp -a "\$BASE/daily_report_automation.py" "\$BASE/daily_report_automation.py.bak.truth_sources_\$STAMP"
echo "pre_backup_ok=\$BASE/backups/truth_sources_\$STAMP"
REMOTE_PRE

echo "=== [2/7] 上传补丁文件 ==="
ssh "$REMOTE" "mkdir -p $BASE/lib $BASE/secure"
scp "$PATCH_DIR/lib/runtime_truth.py" "$PATCH_DIR/lib/push_webhooks.py" "$PATCH_DIR/lib/__init__.py" \
  "$REMOTE:$BASE/lib/"
scp "$PATCH_DIR/routes/wecom_auth.py" "$PATCH_DIR/routes/inventory.py" "$PATCH_DIR/routes/commission_prefill.py" \
  "$REMOTE:$BASE/routes/"
scp "$PATCH_DIR/app.py" "$PATCH_DIR/daily_report_automation.py" "$REMOTE:$BASE/"
scp "$PATCH_DIR/tools/backup_jingrui_daily.sh" "$PATCH_DIR/tools/backup_verify.sh" \
  "$PATCH_DIR/tools/smoke_readonly.sh" "$PATCH_DIR/tools/quality_monitor.py" \
  "$PATCH_DIR/tools/monthly_archive.sh" "$PATCH_DIR/tools/audit_truth_sources.py" \
  "$REMOTE:$BASE/tools/"
scp "$PATCH_DIR/secure/push_webhooks.env.example" "$REMOTE:$BASE/secure/push_webhooks.env.example"

echo "=== [3/7] 初始化 push_webhooks.env（若缺失）==="
ssh "$REMOTE" "bash -s" <<'REMOTE_PUSH'
set -euo pipefail
BASE="/opt/jingrui-daily-v2"
ENV="$BASE/secure/push_webhooks.env"
if [[ ! -f "$ENV" ]]; then
  python3 - "$BASE/config.json" "$ENV" <<'PY'
import json, os, sys
cfg_path, env_path = sys.argv[1:3]
cfg = json.load(open(cfg_path, encoding="utf-8"))
wechat = (cfg.get("wechat_webhook") or "").strip()
feishu = (cfg.get("feishu_webhook") or "").strip()
if not wechat or not feishu:
    raise SystemExit("config.json 缺少 webhook，需手工创建 secure/push_webhooks.env")
with open(env_path, "w", encoding="utf-8") as f:
    f.write(f"WECHAT_WEBHOOK={wechat}\nFEISHU_WEBHOOK={feishu}\n")
os.chmod(env_path, 0o600)
PY
fi
REMOTE_PUSH

echo "=== [4/7] py_compile ==="
ssh "$REMOTE" "cd $BASE && python3 -m py_compile app.py daily_report_automation.py lib/runtime_truth.py lib/push_webhooks.py routes/wecom_auth.py routes/inventory.py routes/commission_prefill.py tools/audit_truth_sources.py tools/quality_monitor.py"

echo "=== [5/7] 立即双库系统备份 + 重启 ==="
ssh "$REMOTE" "bash $BASE/tools/backup_jingrui_daily.sh && systemctl restart daily-report-container && sleep 3"

echo "=== [6/7] health + smoke + truth audit ==="
ssh "$REMOTE" "curl -fsS http://127.0.0.1:8898/health && bash $BASE/tools/smoke_readonly.sh && python3 $BASE/tools/audit_truth_sources.py"

echo "=== [7/7] 完成 ==="
echo "回滚锚点: app.py.bak.truth_sources_${STAMP} + backups/truth_sources_${STAMP}/"
echo "请轮换曾写入源码的旧 webhook 凭证。"
