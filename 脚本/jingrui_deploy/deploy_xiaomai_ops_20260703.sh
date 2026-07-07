#!/usr/bin/env bash
# 小麦经营中台 · 日常运营模块部署（2026-07-03）
# 用法：bash 脚本/jingrui_deploy/deploy_xiaomai_ops_20260703.sh
set -euo pipefail

REMOTE="root@81.70.174.77"
BASE="/opt/jingrui-daily-v2"
STAMP="$(date +%Y%m%d_%H%M%S)"
WORKSPACE="/Users/sardguo/Desktop/AI工作台"
PATCH_ROUTES="$WORKSPACE/暂存/audit_20260703/routes_xiaomai_ops.py"
PATCH_ROUTES_SRC="$WORKSPACE/../鲸锐工作台/技术系统/05_小麦并轨对接/patches/routes_xiaomai_ops.py"
PATCH_HTML="$WORKSPACE/暂存/xiaomai_dashboard_content_ops.html"
SYNC_PATCH="$WORKSPACE/暂存/audit_20260703/xiaomai_sync_inst_report_patch.py"

if [[ ! -f "$PATCH_ROUTES" && -f "$PATCH_ROUTES_SRC" ]]; then
  mkdir -p "$(dirname "$PATCH_ROUTES")"
  cp "$PATCH_ROUTES_SRC" "$PATCH_ROUTES"
fi
if [[ ! -f "$PATCH_ROUTES" ]]; then
  echo "缺少 routes_xiaomai_ops.py" >&2
  exit 1
fi

echo "==> 备份生产文件"
ssh "$REMOTE" "cd $BASE && \
  cp html/xiaomai_dashboard_content.html html/xiaomai_dashboard_content.html.bak.ops_${STAMP} && \
  cp routes/__init__.py routes/__init__.py.bak.ops_${STAMP} && \
  cp tools/xiaomai_sync.py tools/xiaomai_sync.py.bak.ops_${STAMP}"

echo "==> 上传 routes/xiaomai_ops.py"
scp "$PATCH_ROUTES" "$REMOTE:$BASE/routes/xiaomai_ops.py"

echo "==> 上传看板 HTML"
scp "$PATCH_HTML" "$REMOTE:$BASE/html/xiaomai_dashboard_content.html"

echo "==> 注册 routes/__init__.py import"
ssh "$REMOTE" "grep -q 'xiaomai_ops' $BASE/routes/__init__.py || \
  sed -i.bak.ops_${STAMP} '/from . import xiaomai_reconcile/a\\
from . import xiaomai_ops  # noqa: F401  # daily ops briefing' $BASE/routes/__init__.py"

echo "==> 应用 inst_report 同步补丁（若存在）"
if [[ -f "$SYNC_PATCH" ]]; then
  scp "$SYNC_PATCH" "$REMOTE:/tmp/xiaomai_sync_inst_report_patch.py"
  ssh "$REMOTE" "python3 /tmp/xiaomai_sync_inst_report_patch.py $BASE/tools/xiaomai_sync.py"
fi

echo "==> 重启 daily-report"
ssh "$REMOTE" "systemctl restart daily-report && sleep 2 && systemctl is-active daily-report"

echo "==> smoke health"
ssh "$REMOTE" "curl -sS http://127.0.0.1:8898/health"

echo "完成。回滚："
echo "  ssh $REMOTE 'cd $BASE && cp html/xiaomai_dashboard_content.html.bak.ops_${STAMP} html/xiaomai_dashboard_content.html && cp routes/__init__.py.bak.ops_${STAMP} routes/__init__.py && rm -f routes/xiaomai_ops.py && systemctl restart daily-report'"
