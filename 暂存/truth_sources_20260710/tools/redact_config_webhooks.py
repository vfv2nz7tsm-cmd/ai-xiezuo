#!/usr/bin/env python3
"""从 config.json 移除 webhook 明文，统一改由 secure/push_webhooks.env 提供。"""
import json
import os
import sys

BASE = sys.argv[1] if len(sys.argv) > 1 else "/opt/jingrui-daily-v2"
cfg_path = os.path.join(BASE, "config.json")
if not os.path.isfile(cfg_path):
    raise SystemExit(0)
with open(cfg_path, "r", encoding="utf-8") as f:
    cfg = json.load(f)
changed = False
for k in ("wechat_webhook", "feishu_webhook"):
    if cfg.pop(k, None):
        changed = True
if changed:
    with open(cfg_path, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)
    os.chmod(cfg_path, 0o600)
print("ok" if changed else "noop")
