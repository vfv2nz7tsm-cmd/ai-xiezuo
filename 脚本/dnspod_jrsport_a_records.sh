#!/usr/bin/env bash
# jrsport.cn → 81.70.174.77（@ 与 www 各一条 A 记录）
# 需要腾讯云 API 密钥具备 dnspod:CreateRecord 权限（主账号或已授权子用户）
set -euo pipefail

IP="81.70.174.77"
DOMAIN="jrsport.cn"
TCCLI="${TCCLI:-/Users/sardguo/Library/Python/3.9/bin/tccli}"

if ! command -v "$TCCLI" >/dev/null 2>&1; then
  echo "未找到 tccli，请安装：pip3 install tccli"
  exit 1
fi

create_a() {
  local sub="$1"
  echo "→ 添加 A 记录：${sub}.${DOMAIN} → ${IP}"
  "$TCCLI" dnspod CreateRecord \
    --Domain "$DOMAIN" \
    --SubDomain "$sub" \
    --RecordType A \
    --RecordLine "默认" \
    --Value "$IP" \
    --TTL 600
}

for sub in '@' 'www'; do
  create_a "$sub" || {
    echo ""
    echo "失败：当前 API 身份可能没有 dnspod:CreateRecord 权限。"
    echo "任选其一："
    echo "  1) 浏览器打开 https://console.dnspod.cn/dns/list/detail/jrsport.cn/record 手动添加两条 A 记录"
    echo "  2) 在 CAM 给子用户附加「DNSPod 全读写」或 QcloudDNSFullAccess 后重跑本脚本"
    exit 1
  }
done

echo ""
echo "当前解析记录："
"$TCCLI" dnspod DescribeRecordList --Domain "$DOMAIN" --Limit 50 \
  | python3 -c "import sys,json; d=json.load(sys.stdin); [print(f\"{r['Type']:4} {r['Name']:6} -> {r['Value']}\") for r in d.get('RecordList',[])]"

echo ""
echo "公网验证（生效约 5–10 分钟）："
echo "  dig +short jrsport.cn A"
echo "  dig +short www.jrsport.cn A"
