#!/usr/bin/env bash
# 用法：./set_icp_footer.sh '宁ICP备2026xxxxxx号-1'
# 更新 V3 包 footer.js；若 ALLOW_PROD=1 且已「干吧」，再同步生产。
set -euo pipefail

ICP="${1:-}"
if [[ -z "$ICP" ]]; then
  echo "用法: $0 '宁ICP备xxxxxxxx号-1'"
  exit 1
fi

BUNDLE="/Volumes/Lexar2T/AI协作/暂存/jingrui-v3-bundle_20260602/html/footer.js"
if [[ ! -f "$BUNDLE" ]]; then
  echo "未找到 $BUNDLE"
  exit 1
fi

python3 - "$ICP" "$BUNDLE" <<'PY'
import re, sys
icp, path = sys.argv[1], sys.argv[2]
text = open(path, encoding='utf-8').read()
new, n = re.subn(r"var ICP_NUMBER = '[^']*';", f"var ICP_NUMBER = '{icp}';", text, count=1)
if n != 1:
    raise SystemExit('ICP_NUMBER 行未找到')
open(path, 'w', encoding='utf-8').write(new)
print('已更新', path)
PY

if [[ "${ALLOW_PROD:-}" == "1" ]]; then
  ssh root@81.70.174.77 "python3 -c \"
import re
p='/opt/jingrui-daily-v2/html/footer.js'
t=open(p).read()
t,n=re.subn(r\\\"var ICP_NUMBER = '[^']*';\\\", \\\"var ICP_NUMBER = '${ICP}';\\\", t, count=1)
assert n==1
open(p,'w').write(t)
print('生产 footer.js 已更新')
\""
fi
