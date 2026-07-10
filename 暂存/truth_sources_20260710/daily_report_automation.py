#!/usr/bin/env python3
"""
鲸锐体育日报自动汇总脚本 v4
功能：
1. 从日报服务器(81.70.174.77:8898)获取人工填报数据（教练/校长提交）
2. 生成汇总报表（带目标对比、未填报名单）
3. 推送到飞书群 + 企业微信群
4. 备份数据到归档目录

数据来源：日报系统人工填报（主） + 飞书群汇总（辅助）
"""

import os
import sys
import json
import shutil
import requests
from tools.daily_report_xiaomai_section import build_xiaomai_reconcile_section
from collections import defaultdict
from datetime import datetime, timedelta
import sqlite3
import calendar

SCRIPT_DIR = "/opt/jingrui-daily-v2"
sys.path.insert(0, SCRIPT_DIR)
from utils.internal_auth import auth_headers

ARCHIVE_DIR = "/opt/jingrui-daily-v2/generated/daily_reports"
REPORT_DIR = "/opt/jingrui-daily-v2/generated/daily_reports"
LOG_DIR = "/opt/jingrui-daily-v2/logs"

# 日报服务器地址
DAILY_SERVER = "http://127.0.0.1:8898"

WECHAT_WEBHOOK = ""
FEISHU_WEBHOOK = ""


def _load_push_webhooks():
    global WECHAT_WEBHOOK, FEISHU_WEBHOOK
    from lib.push_webhooks import PushWebhookConfigError, load_daily_push_webhooks
    try:
        WECHAT_WEBHOOK, FEISHU_WEBHOOK = load_daily_push_webhooks(required=True)
    except PushWebhookConfigError as exc:
        print(f"  ❌ {exc}", file=sys.stderr)
        WECHAT_WEBHOOK = ""
        FEISHU_WEBHOOK = ""


def _load_runtime_principals():
    from lib.runtime_truth import load_active_principals
    return load_active_principals()


def _load_runtime_aliases():
    from lib.runtime_truth import load_campus_aliases
    return load_campus_aliases()


def ensure_directories():
    for dir_path in [ARCHIVE_DIR, REPORT_DIR, LOG_DIR]:
        os.makedirs(dir_path, exist_ok=True)
    print(f"✅ 目录检查完成")


def success_marker_path(date):
    year_month = date[:7]
    return os.path.join(REPORT_DIR, year_month, f".daily_report_success_{date}.json")


def has_success_marker(date):
    marker_path = success_marker_path(date)
    report_path = os.path.join(REPORT_DIR, f"daily_report_{date}.md")
    if not os.path.exists(marker_path) or not os.path.exists(report_path):
        return False
    try:
        with open(marker_path, 'r', encoding='utf-8') as f:
            marker = json.load(f)
        return bool(marker.get('success') and marker.get('wechat_success'))
    except Exception:
        return False


def write_success_marker(date, file_path, feishu_success, wechat_success, backup_success):
    marker_path = success_marker_path(date)
    os.makedirs(os.path.dirname(marker_path), exist_ok=True)
    marker = {
        'success': True,
        'date': date,
        'file_path': file_path,
        'feishu_success': bool(feishu_success),
        'wechat_success': bool(wechat_success),
        'backup_success': bool(backup_success),
        'finished_at': datetime.now().isoformat(),
    }
    with open(marker_path, 'w', encoding='utf-8') as f:
        json.dump(marker, f, ensure_ascii=False, indent=2)


def normalize_campus(campus):
    """统一校区主数据，避免历史名称变动导致日报统计失真。"""
    campus = (campus or '').strip()
    return _load_runtime_aliases().get(campus, campus)


def _load_consult_campuses():
    """有顾问岗且需提报的校区（来自花名册 staff_members）。"""
    db_path = os.path.join(SCRIPT_DIR, 'data/reports.sqlite3')
    campuses = set()
    try:
        conn = sqlite3.connect(db_path, timeout=10)
        rows = conn.execute(
            """
            SELECT DISTINCT campus FROM staff_members
            WHERE role='consult' AND need_report=1
              AND COALESCE(status, 'active') IN ('active', '正式')
            """
        ).fetchall()
        conn.close()
        for row in rows:
            c = normalize_campus(row[0])
            if c:
                campuses.add(c)
    except Exception as e:
        print(f"  ⚠️ 读取顾问花名册失败: {e}")
    return campuses


def _month_principal_revenue(month, up_to_date):
    """月累计校长口径营收（至指定日期）。"""
    db_path = os.path.join(SCRIPT_DIR, 'data/reports.sqlite3')
    try:
        conn = sqlite3.connect(db_path, timeout=10)
        row = conn.execute(
            """
            SELECT COALESCE(SUM(CAST(json_extract(payload_json, '$.revenue') AS REAL)), 0)
            FROM reports
            WHERE date LIKE ? AND date <= ? AND type='principal'
            """,
            (month + '-%', up_to_date),
        ).fetchone()
        conn.close()
        return float(row[0] or 0)
    except Exception:
        return 0.0


def _build_target_section(date, today_revenue):
    """从 jingrui.db campus_targets 生成目标对比区块。"""
    month = date[:7]
    db_path = os.path.join(SCRIPT_DIR, 'jingrui.db')
    try:
        conn = sqlite3.connect(db_path, timeout=10)
        rows = conn.execute(
            "SELECT campus, revenue FROM campus_targets WHERE month=?",
            (month,),
        ).fetchall()
        conn.close()
    except Exception:
        return ""

    if not rows:
        return ""

    total_target_wan = sum(float(r[1] or 0) for r in rows)
    if total_target_wan <= 0:
        return ""

    year, mon, day = int(date[:4]), int(date[5:7]), int(date[8:10])
    days_in_month = calendar.monthrange(year, mon)[1]
    progress_pct = round(day / days_in_month * 100, 1)
    daily_target_yuan = total_target_wan * 10000 / days_in_month
    month_cumulative = _month_principal_revenue(month, date)
    month_pct = round(month_cumulative / (total_target_wan * 10000) * 100, 1) if total_target_wan else 0

    return f"""
### 📈 目标对比
| 指标 | 数值 |
|------|------|
| 本月营收目标 | {total_target_wan:.2f} 万 |
| 时间进度（自然日） | {progress_pct}%（第 {day}/{days_in_month} 天） |
| 今日实际营收 | ¥{today_revenue:,.2f} |
| 日均目标（折算） | ¥{daily_target_yuan:,.2f} |
| 月累计营收 | ¥{month_cumulative:,.2f}（占目标 {month_pct}%） |
"""


def collect_daily_data(date=None):
    """从日报服务器获取人工填报的数据"""
    if date is None:
        date = datetime.now().strftime('%Y-%m-%d')
    print(f"[{datetime.now().strftime('%H:%M:%S')}] 从日报系统获取 {date} 的人工填报数据...")
    try:
        resp = requests.get(
            f"{DAILY_SERVER}/api/reports",
            params={'date': date},
            headers=auth_headers(),
            timeout=15
        )
        resp.raise_for_status()
        result = resp.json()

        # API 直接返回 {reports: [...]}，不包裹 success 字段
        reports = result.get('reports', [])
        print(f"  📋 获取到 {len(reports)} 条填报记录")

        if not reports:
            raise Exception("当日暂无填报记录，请确认教练/校长已提交日报")

        # 汇总数据
        data = _aggregate_reports(reports, date)

        print(f"  ✅ 数据汇总完成")
        print(f"     - 今日营收: ¥{data['revenue']['total_revenue']:,.2f}")
        print(f"     - 顾问新签人数: {data['sales'].get('consult_new_num', 0)} 人")
        print(f"     - 出勤人次: {data['consumption']['attended_students']} 人次")
        print(f"     - 课消金额: ¥{data['consumption']['consumption_amount']:,.2f}")
        return data

    except requests.exceptions.ConnectionError:
        raise Exception("无法连接日报服务器 (81.70.174.77:8898)")
    except requests.exceptions.Timeout:
        raise Exception("请求超时")
    except Exception as e:
        raise Exception(f"数据收集失败: {e}")


def _aggregate_reports(reports, date):
    expected_principals = _load_runtime_principals()
    """
    汇总人工填报的日报数据
    v2口径：
    1. 今日营收以校长(principal)的revenue字段作为官方口径，不再和顾问/教练销售字段混加，避免重复计算。
    2. 顾问/教练的销售数据作为经营拆解与校验口径单独输出。
    3. 课消数据来源：教练(coach)的consume_num/consume_amt/consume_hours字段。

    兜底去重：同一 (name, type) 只取最后一条（submitted_at 最新），
    防止前端多次提交或服务端旧数据混入导致课消虚高。
    """
    # ---- 去重：同 date+campus+name+type 保留最后一条（submitted_at 最大） ----
    dedup = {}
    for r in reports:
        campus = normalize_campus(r.get('campus', ''))
        r['campus'] = campus
        key = (r.get('date', date), campus, r.get('name', ''), r.get('type', ''))
        existing = dedup.get(key)
        if existing is None:
            dedup[key] = r
        else:
            # 取 submitted_at 较新的那条
            if r.get('submitted_at', '') >= existing.get('submitted_at', ''):
                dedup[key] = r
    dup_count = len(reports) - len(dedup)
    if dup_count > 0:
        dup_names = [k[2] for k, v in dedup.items()
                     if sum(
                         1 for r in reports
                         if normalize_campus(r.get('campus', '')) == k[1]
                         and r.get('name') == k[2]
                         and r.get('type') == k[3]
                     ) > 1]
        print(f"  ⚠️ 去重：发现 {dup_count} 条重复记录，已自动取最新提交（涉及：{', '.join(dup_names)}）")
    reports = list(dedup.values())
    # ---- 去重结束 ----

    total_revenue = 0          # 校长口径：校区官方营收

    attended_students = 0      # 消课人次
    consumption_amount = 0     # 课消金额
    total_lessons = 0          # 总课时

    principal_present_total = 0
    principal_leave_total = 0
    principal_absent_total = 0
    total_principal_consume = 0

    consult_new_amt_total = 0
    consult_new_num_total = 0
    consult_renew_amt_total = 0
    consult_renew_num_total = 0
    consult_follow_total = 0
    consult_call_total = 0

    coach_new_sign_total = 0
    coach_trial_convert_total = 0
    coach_leads_total = 0

    campus_metrics = {}
    coach_details = []
    all_campuses_seen = set()

    def ensure_campus_metrics(campus):
        if campus not in campus_metrics:
            campus_metrics[campus] = {
                'campus': campus,
                'principal': expected_principals.get(campus, '-'),
                'principal_submitted': False,
                'principal_revenue': 0,
                'principal_consume': 0,
                'principal_present': 0,
                'principal_leave': 0,
                'principal_absent': 0,
                'coach_consume_amt': 0,
                'coach_consume_num': 0,
                'coach_consume_hours': 0,
                'coach_submit_count': 0,
                'coach_zero_submit_count': 0,
                'coach_positive_details': [],
                'consult_submit_count': 0,
                'consult_new_amt': 0,
                'consult_new_num': 0,
                'consult_renew_amt': 0,
                'consult_renew_num': 0,
                'consult_follow_num': 0,
                'consult_call_num': 0,
                'coach_new_sign': 0,
                'coach_trial_convert': 0,
                'coach_leads': 0,
                'refund_amount_reported': 0,
            }
        return campus_metrics[campus]

    for r in reports:
        role_type = r.get('type', '')
        campus = normalize_campus(r.get('campus', ''))
        name = r.get('name', '')
        if campus:
            all_campuses_seen.add(campus)
        campus_data = ensure_campus_metrics(campus)

        if role_type == 'principal':
            # 校长填报：官方口径
            revenue = r.get('revenue', 0) or 0
            total_revenue += revenue
            campus_data['principal_submitted'] = True
            campus_data['principal'] = name or campus_data['principal']
            campus_data['principal_revenue'] += revenue
            campus_data['principal_consume'] += r.get('consume', 0) or 0
            campus_data['principal_present'] += r.get('present', 0) or 0
            campus_data['principal_leave'] += r.get('leave', 0) or 0
            campus_data['principal_absent'] += r.get('absent', 0) or 0
            campus_data['refund_amount_reported'] += r.get('refund_amount', 0) or 0

            principal_present_total += r.get('present', 0) or 0
            principal_leave_total += r.get('leave', 0) or 0
            principal_absent_total += r.get('absent', 0) or 0
            total_principal_consume += r.get('consume', 0) or 0

        elif role_type == 'coach':
            # 教练填报：课消执行 + 销售辅助口径
            consume_num = r.get('consume_num', 0) or 0
            consume_amt = r.get('consume_amt', 0) or 0
            consume_hours = r.get('consume_hours', 0) or 0
            new_sign = r.get('new_sign', 0) or 0
            trial_convert = r.get('trial_convert', 0) or 0
            leads = r.get('leads', 0) or 0

            attended_students += consume_num
            consumption_amount += consume_amt
            total_lessons += consume_hours
            coach_new_sign_total += new_sign
            coach_trial_convert_total += trial_convert
            coach_leads_total += leads

            campus_data['coach_submit_count'] += 1
            campus_data['coach_consume_amt'] += consume_amt
            campus_data['coach_consume_num'] += consume_num
            campus_data['coach_consume_hours'] += consume_hours
            campus_data['coach_new_sign'] += new_sign
            campus_data['coach_trial_convert'] += trial_convert
            campus_data['coach_leads'] += leads
            campus_data['refund_amount_reported'] += r.get('refund_amount', 0) or 0

            if consume_num > 0 or consume_amt > 0:
                detail = {
                    'campus': campus,
                    'coach': name,
                    'consume_num': consume_num,
                    'consume_amt': consume_amt,
                }
                coach_details.append(detail)
                campus_data['coach_positive_details'].append(detail)
            else:
                campus_data['coach_zero_submit_count'] += 1

        elif role_type == 'consult':
            # 顾问填报：销售与跟进执行口径
            new_amt = r.get('new_amt', 0) or 0
            new_num = r.get('new_num', 0) or 0
            renew_amt = r.get('renew_amt', 0) or 0
            renew_num = r.get('renew_num', 0) or 0
            follow_num = r.get('follow_num', 0) or 0
            call_num = r.get('call_num', 0) or 0

            consult_new_amt_total += new_amt
            consult_new_num_total += new_num
            consult_renew_amt_total += renew_amt
            consult_renew_num_total += renew_num
            consult_follow_total += follow_num
            consult_call_total += call_num

            campus_data['consult_submit_count'] += 1
            campus_data['consult_new_amt'] += new_amt
            campus_data['consult_new_num'] += new_num
            campus_data['consult_renew_amt'] += renew_amt
            campus_data['consult_renew_num'] += renew_num
            campus_data['consult_follow_num'] += follow_num
            campus_data['consult_call_num'] += call_num
            campus_data['refund_amount_reported'] += r.get('refund_amount', 0) or 0

    expected_campuses = sorted(expected_principals.keys())
    unexpected_campuses = sorted(c for c in all_campuses_seen if c not in expected_principals)
    for campus in expected_campuses:
        ensure_campus_metrics(campus)

    return {
        'success': True,
        'date': date,
        'source': 'daily_server',
        'reports_count': len(reports),
        'revenue': {
            'total_revenue': total_revenue,
            'campus_detail': {
                c: {
                    'campus': c,
                    'principal': v['principal'],
                    'revenue': v['principal_revenue'],
                } for c, v in campus_metrics.items()
            },
        },
        'sales': {
            'consult_new_amt': consult_new_amt_total,
            'consult_new_num': consult_new_num_total,
            'consult_renew_amt': consult_renew_amt_total,
            'consult_renew_num': consult_renew_num_total,
            'consult_follow_num': consult_follow_total,
            'consult_call_num': consult_call_total,
            'coach_new_sign': coach_new_sign_total,
            'coach_trial_convert': coach_trial_convert_total,
            'coach_leads': coach_leads_total,
        },
        'consumption': {
            'attended_students': attended_students,
            'consumption_amount': consumption_amount,
            'total_lessons': total_lessons,
            'coach_detail': coach_details,
        },
        'operations': {
            'principal_present_total': principal_present_total,
            'principal_leave_total': principal_leave_total,
            'principal_absent_total': principal_absent_total,
            'principal_consume_total': total_principal_consume,
        },
        'coverage': {
            'expected_campuses': expected_campuses,
            'unexpected_campuses': unexpected_campuses,
        },
        'campus_metrics': campus_metrics,
        'submitted_names': list(set((r.get('name', ''), r.get('type', '')) for r in reports if r.get('name'))),
        'raw_reports': reports,  # 保留原始数据用于未填报检测
        'collected_at': datetime.now().isoformat()
    }


def generate_summary_report(data, date=None):
    expected_principals = _load_runtime_principals()
    if date is None:
        date = datetime.now().strftime('%Y-%m-%d')
    print(f"[{datetime.now().strftime('%H:%M:%S')}] 生成汇总报表...")
    try:
        revenue = data.get('revenue', {})
        sales = data.get('sales', {})
        consumption = data.get('consumption', {})
        operations = data.get('operations', {})
        campus_metrics = data.get('campus_metrics', {})
        coverage = data.get('coverage', {})
        reports_count = data.get('reports_count', 0)
        raw_reports = data.get('raw_reports', [])
        consult_campuses = _load_consult_campuses()

        # ========== 未填报名单检测 ==========
        submitted_names = set()
        for r in raw_reports:
            name = r.get('name', '')
            rtype = r.get('type', '')
            if name:
                submitted_names.add((name, rtype))

        missing_principals = []
        for campus, principal in sorted(expected_principals.items(), key=lambda x: x[0]):
            if (principal, 'principal') not in submitted_names:
                missing_principals.append({'campus': campus, 'name': principal})

        # ========== 各校区营收（8个全量显示）==========
        actual_campus_detail = revenue.get('campus_detail', {})
        campus_lines = []
        for campus in sorted(expected_principals.keys()):
            if campus in actual_campus_detail:
                info = actual_campus_detail[campus]
                rev = info.get('revenue', 0)
                pname = info.get('principal', expected_principals.get(campus, '-'))
                if rev > 0:
                    campus_lines.append(f"| {campus} | ¥{rev:,.2f} | {pname} |")
                else:
                    campus_lines.append(f"| {campus} | ¥0.00 | {pname} |")
            else:
                pname = expected_principals.get(campus, '-')
                campus_lines.append(f"| **{campus}** | ❌ **未填报** | **{pname}** |")
        campus_section = f"\n### 💰 各校区营收\n| 校区 | 营收 | 填报人 |\n|------|------|------|\n" + "\n".join(campus_lines) + "\n"

        # ========== 课消排行 ==========
        consume_rank = sorted(
            [
                (
                    campus,
                    campus_metrics.get(campus, {}).get('coach_consume_amt', 0),
                    campus_metrics.get(campus, {}).get('coach_consume_num', 0),
                )
                for campus in sorted(expected_principals.keys())
            ],
            key=lambda x: (-x[1], -x[2], x[0])
        )
        consume_rank_lines = []
        for idx, (campus, amt, num) in enumerate(consume_rank, 1):
            consume_rank_lines.append(f"| {idx} | {campus} | ¥{amt:,.2f} | {num} |")
        consume_rank_section = (
            "\n### 📊 校区课消排行\n| 排名 | 校区 | 课消金额 | 消课人次 |\n|------|------|----------|----------|\n"
            + "\n".join(consume_rank_lines) + "\n"
        )

        # ========== 教练课消明细 ==========
        coach_lines = []
        for c in consumption.get('coach_detail', []):
            coach_lines.append(f"| {c['campus']} | {c['coach']} | {c['consume_num']}人次 | ¥{c['consume_amt']:,.2f} |")
        if coach_lines:
            consume_detail_section = f"\n### 📝 教练课消明细\n| 校区 | 教练 | 消课人次 | 课消金额 |\n|------|------|---------|--------|\n" + "\n".join(coach_lines) + "\n"
        else:
            consume_detail_section = ""

        # ========== 覆盖率与异常 ==========
        principal_submitted_count = sum(1 for v in campus_metrics.values() if v.get('principal_submitted'))
        consult_campus_list = sorted(consult_campuses) if consult_campuses else []
        consult_covered_count = sum(
            1 for c in consult_campus_list
            if campus_metrics.get(c, {}).get('consult_submit_count', 0) > 0
        )
        consult_campus_total = len(consult_campus_list)
        coach_submit_count = sum(v.get('coach_submit_count', 0) for v in campus_metrics.values())
        coach_zero_submit_count = sum(v.get('coach_zero_submit_count', 0) for v in campus_metrics.values())
        principal_present_total = operations.get('principal_present_total', 0) or 0

        coverage_section = f"""
### ✅ 填报覆盖率
| 指标 | 结果 |
|------|------|
| 校长填报 | {principal_submitted_count}/{len(expected_principals)} |
| 顾问覆盖校区 | {consult_covered_count}/{consult_campus_total if consult_campus_total else '—'} |
| 教练提交人数 | {coach_submit_count} |
| 零值教练提交 | {coach_zero_submit_count} |
| 校长口径在岗 | {principal_present_total} 人 |
"""

        anomaly_lines = []
        if coverage.get('unexpected_campuses'):
            anomaly_lines.append(f"- 出现未在主数据中的校区：{', '.join(coverage['unexpected_campuses'])}。")

        consume_gap = round((operations.get('principal_consume_total', 0) or 0) - (consumption.get('consumption_amount', 0) or 0), 2)
        if abs(consume_gap) >= 100:
            anomaly_lines.append(
                f"- 校长口径校区消课 ¥{operations.get('principal_consume_total', 0):,.2f}，教练口径课消 ¥{consumption.get('consumption_amount', 0):,.2f}，差值 ¥{consume_gap:,.2f}。"
            )

        for campus in sorted(expected_principals.keys()):
            m = campus_metrics.get(campus, {})
            if m.get('principal_submitted') and m.get('principal_present', 0) > 0 and m.get('coach_submit_count', 0) == 0:
                anomaly_lines.append(f"- {campus}：校长填报在岗 {m.get('principal_present', 0)} 人，但教练提交为 0。")
            if m.get('principal_revenue', 0) == 0 and (m.get('consult_new_amt', 0) + m.get('consult_renew_amt', 0) + m.get('coach_new_sign', 0)) > 0:
                anomaly_lines.append(f"- {campus}：销售口径有成交金额，但校长口径营收为 0。")
            if m.get('coach_submit_count', 0) > 0 and m.get('coach_zero_submit_count', 0) == m.get('coach_submit_count', 0):
                anomaly_lines.append(f"- {campus}：教练已提交 {m.get('coach_submit_count', 0)} 人，但全部为零值。")
            if campus in consult_campuses and m.get('consult_submit_count', 0) == 0:
                anomaly_lines.append(f"- {campus}：顾问端无提交记录。")

        anomaly_section = ""
        if anomaly_lines:
            anomaly_section = "\n### ⚠️ 异常数据提示\n" + "\n".join(anomaly_lines[:12]) + "\n"

        # ========== 未填报名单区块 ==========
        missing_section = ""
        if missing_principals:
            missing_lines = []
            for m in missing_principals:
                missing_lines.append(f"| 🔴 {m['campus']} | **{m['name']}** | 校长未提交日报 |")
            missing_section = f"""
### ⚠️ 未填报名单（需处罚）
| 状态 | 校区 | 姓名 | 说明 |
|------|------|------|------|
{chr(10).join(missing_lines)}

> ⚠️ 以上人员当日未填写日报，请及时跟进并按规定处理！
"""

        target_section = _build_target_section(date, revenue.get('total_revenue', 0) or 0)

        db_path = os.path.join(SCRIPT_DIR, 'data/reports.sqlite3')
        try:
            xiaomai_section = build_xiaomai_reconcile_section(db_path, date)
        except Exception:
            xiaomai_section = ""

        report_content = f"""# 📊 鲸锐体育运营日报 ({date})

> 生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | 数据来源：日报系统人工填报 ({reports_count}条)

---

### 💰 营收数据
| 指标 | 数值 |
|------|------|
| 今日营收 | ¥{revenue.get('total_revenue', 0):,.2f} |
| 顾问口径新签人数 | {sales.get('consult_new_num', 0)} 人 |
| 顾问新签金额 | ¥{sales.get('consult_new_amt', 0):,.2f} |
| 顾问续费金额 | ¥{sales.get('consult_renew_amt', 0):,.2f} |
| 教练新签金额 | ¥{sales.get('coach_new_sign', 0):,.2f} |

### 📚 课消数据
| 指标 | 数值 |
|------|------|
| 消课人次 | {consumption.get('attended_students', 0)} 人次 |
| 课消金额 | ¥{consumption.get('consumption_amount', 0):,.2f} |
| 消耗课时 | {consumption.get('total_lessons', 0)} 课时 |

{coverage_section}{campus_section}{consume_rank_section}{consume_detail_section}{missing_section}{anomaly_section}{target_section}{xiaomai_section}
---
*本报告由日报自动化系统生成（数据来源：教练/校长人工填报）*
"""
        report_filename = f"daily_report_{date}.md"
        report_path = os.path.join(REPORT_DIR, report_filename)
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(report_content)
        print(f"  ✅ 报表已生成: {report_path}")
        return {'success': True, 'content': report_content, 'file_path': report_path, 'filename': report_filename}
    except Exception as e:
        import traceback
        traceback.print_exc()
        print(f"  ❌ 报表生成失败: {e}")
        return {'success': False, 'error': str(e)}


def send_to_feishu(content, date=None):
    """推送汇总到飞书群"""
    if date is None:
        date = datetime.now().strftime('%Y-%m-%d')
    if not FEISHU_WEBHOOK:
        print(f"[{datetime.now().strftime('%H:%M:%S')}] ⚠️ 未配置飞书Webhook，跳过飞书推送")
        return False
    print(f"[{datetime.now().strftime('%H:%M:%S')}] 发送报告到飞书群...")
    payload = {
        "msg_type": "interactive",
        "card": {
            "config": {"wide_screen_mode": True},
            "header": {
                "title": {"tag": "plain_text", "content": f"📊 鲸锐体育运营日报 ({date})"},
                "template": "blue"
            },
            "elements": [
                {"tag": "div", "text": {"tag": "lark_md", "content": content}},
                {"tag": "note", "elements": [{"tag": "plain_text", "content": f"推送时间：{datetime.now().strftime('%H:%M')} | 数据来源：日报系统人工填报"}]}
            ]
        }
    }
    try:
        response = requests.post(FEISHU_WEBHOOK, json=payload, headers={"Content-Type": "application/json"}, timeout=10)
        if response.status_code == 200:
            result = response.json()
            if result.get('code') == 0:
                print(f"  ✅ 飞书发送成功")
                return True
            else:
                print(f"  ❌ 飞书发送失败: {result.get('msg')}")
                return False
        else:
            print(f"  ❌ 飞书发送失败: HTTP {response.status_code}")
            return False
    except Exception as e:
        print(f"  ❌ 飞书发送异常: {e}")
        return False


def send_to_wechat(content, date=None):
    """推送汇总到企业微信群"""
    if date is None:
        date = datetime.now().strftime('%Y-%m-%d')
    if not WECHAT_WEBHOOK:
        print(f"[{datetime.now().strftime('%H:%M:%S')}] ⚠️ 未配置企业微信Webhook，跳过发送")
        return False
    print(f"[{datetime.now().strftime('%H:%M:%S')}] 发送报告到企业微信群...")
    payload = {
        "msgtype": "markdown",
        "markdown": {
            "content": f"**📊 鲸锐体育运营日报 ({date})**\n\n{content}\n\n> 推送时间：{datetime.now().strftime('%H:%M')} | 数据来源：日报系统人工填报"
        }
    }
    try:
        response = requests.post(WECHAT_WEBHOOK, json=payload, headers={"Content-Type": "application/json"}, timeout=10)
        if response.status_code == 200:
            result = response.json()
            if result.get('errcode') == 0:
                print(f"  ✅ 企业微信发送成功")
                return True
            else:
                print(f"  ❌ 企业微信发送失败: {result.get('errmsg')}")
                return False
        else:
            print(f"  ❌ 企业微信发送失败: HTTP {response.status_code}")
            return False
    except Exception as e:
        print(f"  ❌ 企业微信发送异常: {e}")
        return False


def backup_data(data, date=None):
    if date is None:
        date = datetime.now().strftime('%Y-%m-%d')
    print(f"[{datetime.now().strftime('%H:%M:%S')}] 备份数据到归档目录...")
    try:
        year_month = date[:7]
        month_dir = os.path.join(ARCHIVE_DIR, year_month)
        os.makedirs(month_dir, exist_ok=True)
        data_filename = f"raw_data_{date}.json"
        data_path = os.path.join(month_dir, data_filename)
        with open(data_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"  ✅ 数据已备份: {data_path}")
        cleanup_old_backups()
        return True
    except Exception as e:
        print(f"  ❌ 数据备份失败: {e}")
        return False


def cleanup_old_backups():
    cutoff_date = datetime.now() - timedelta(days=90)
    try:
        for item in os.listdir(ARCHIVE_DIR):
            item_path = os.path.join(ARCHIVE_DIR, item)
            if os.path.isdir(item_path):
                try:
                    dir_date = datetime.strptime(item, '%Y-%m')
                    if dir_date < cutoff_date:
                        shutil.rmtree(item_path)
                        print(f"  🗑️  清理旧备份: {item}")
                except ValueError:
                    pass
    except Exception as e:
        print(f"  ⚠️ 清理旧备份时出错: {e}")


def write_log(message):
    log_file = os.path.join(LOG_DIR, f"automation_{datetime.now().strftime('%Y%m')}.log")
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    with open(log_file, 'a', encoding='utf-8') as f:
        f.write(f"[{timestamp}] {message}\n")


def main():
    print("=" * 60)
    print("鲸锐体育日报自动汇总")
    print(f"执行时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    args = sys.argv[1:]
    skip_if_success = '--skip-if-success' in args
    force = '--force' in args
    no_push = '--no-push' in args
    if '--yesterday' in args:
        date = (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d')
    else:
        date = next((arg for arg in args if not arg.startswith('--')), None)
    if date is None:
        date = datetime.now().strftime('%Y-%m-%d')
    print(f"处理日期: {date}")
    print()
    ensure_directories()
    if not no_push:
        _load_push_webhooks()
        if not WECHAT_WEBHOOK or not FEISHU_WEBHOOK:
            error_msg = "推送 webhook 未配置，请设置 secure/push_webhooks.env"
            print(f"❌ {error_msg}")
            write_log(f"ERROR: {error_msg}")
            sys.exit(1)
    if skip_if_success and not force and has_success_marker(date):
        msg = f"SKIP: {date} 已有成功生成和企业微信推送记录，跳过重复执行"
        print(f"✅ {msg}")
        write_log(msg)
        return 0
    try:
        data = collect_daily_data(date)
    except Exception as e:
        error_msg = f"数据收集失败: {e}"
        print(f"❌ {error_msg}")
        write_log(f"ERROR: {error_msg}")
        sys.exit(1)
    if not data.get('success'):
        error_msg = f"数据收集失败: {data.get('error', '未知错误')}"
        print(f"❌ {error_msg}")
        write_log(f"ERROR: {error_msg}")
        sys.exit(1)
    report = generate_summary_report(data, date)
    if not report.get('success'):
        error_msg = f"报表生成失败: {report.get('error', '未知错误')}"
        print(f"❌ {error_msg}")
        write_log(f"ERROR: {error_msg}")
        sys.exit(1)
    # 同时推送到飞书群和企业微信群
    if no_push:
        print("⚠️ --no-push 已启用，仅生成报表和备份，不推送群机器人")
        feishu_success = False
        wechat_success = False
    else:
        feishu_success = send_to_feishu(report['content'], date)
        wechat_success = send_to_wechat(report['content'], date)
    backup_success = backup_data(data, date)
    print()
    print("=" * 60)
    print("执行结果汇总")
    print("=" * 60)
    print(f"✅ 数据收集: 成功（来源：日报系统人工填报）")
    print(f"✅ 报表生成: 成功 ({report['file_path']})")
    print(f"{'✅' if feishu_success else '⚠️'} 飞书推送: {'成功' if feishu_success else '失败'}")
    print(f"{'✅' if wechat_success else '⚠️'} 企业微信推送: {'成功' if wechat_success else '失败'}")
    print(f"✅ 数据备份: {'成功' if backup_success else '失败'}")
    print("=" * 60)
    write_log(f"SUCCESS: 日报生成完成 date={date}, feishu={feishu_success}, wechat={wechat_success}, backup={backup_success}")
    if not no_push:
        write_success_marker(date, report['file_path'], feishu_success, wechat_success, backup_success)
    return 0


if __name__ == "__main__":
    sys.exit(main())
