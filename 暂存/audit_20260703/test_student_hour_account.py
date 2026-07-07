#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""临时测试：小麦新接口 open.listStudentClassHourInfo 学生课时账户。只读。"""
import json
import sqlite3
import sys
import time

sys.path.insert(0, "/opt/jingrui-daily-v2/tools")
from xiaomai_sync import XiaomaiClient

CONFIG = "/opt/jingrui-daily-v2/secure/xiaomaiapi_config.json"
DB = "/opt/jingrui-daily-v2/data/reports.sqlite3"
METHOD = "open.listStudentClassHourInfo"

client = XiaomaiClient(CONFIG)

conn = sqlite3.connect(DB)
conn.row_factory = sqlite3.Row
rows = conn.execute(
    "SELECT student_id, inst_id, campus, student_name, student_type "
    "FROM xiaomai_students "
    "WHERE inst_id IS NOT NULL AND inst_id != '' "
    "ORDER BY updated_at DESC LIMIT 8"
).fetchall()

print(f"抽样 {len(rows)} 个学生测试 {METHOD}\n")
for r in rows:
    sid = r["student_id"]
    inst = r["inst_id"]
    biz = {"instId": inst, "studentId": sid}
    try:
        res = client.call(METHOD, biz)
    except Exception as e:
        print(f"[ERR] {r['campus']} {r['student_name']} sid={sid}: {e}")
        time.sleep(0.3)
        continue
    # 返回可能是 list 或 dict
    if isinstance(res, dict) and "records" in res:
        accts = res.get("records") or []
    elif isinstance(res, list):
        accts = res
    else:
        accts = [res] if res else []
    print(f"=== {r['campus']} | {r['student_name']} | {r['student_type']} | sid={sid} | 账户数={len(accts)}")
    for a in accts:
        if not isinstance(a, dict):
            print("   raw:", a)
            continue
        ci = a.get("courseInfo") or {}
        print(
            "   course={} feeType={} state={} 购买={} 赠送={} 剩余有效购买={} 剩余有效赠送={} 剩余金额={} 总额={} 已消耗额={}".format(
                ci.get("name") or a.get("courseId"),
                a.get("courseFeeType"),
                a.get("state"),
                a.get("purchaseLessons"),
                a.get("giftLessons"),
                a.get("leftPurchaseValidLessons"),
                a.get("leftGiftValidLessons"),
                a.get("leftCost"),
                a.get("totalCost"),
                a.get("finishCost"),
            )
        )
    time.sleep(0.3)

# 打印一条完整原始返回，便于看真实字段
print("\n--- 完整原始返回样例（首个有账户的学生）---")
for r in rows:
    try:
        res = client.call(METHOD, {"instId": r["inst_id"], "studentId": r["student_id"]})
    except Exception:
        continue
    if res:
        print(json.dumps(res, ensure_ascii=False, indent=2)[:3000])
        break
    time.sleep(0.3)
