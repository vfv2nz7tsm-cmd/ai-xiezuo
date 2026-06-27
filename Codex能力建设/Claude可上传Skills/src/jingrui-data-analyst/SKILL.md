---
name: jingrui-data-analyst
description: Analyze Jingrui Sports spreadsheets, tables, operational exports, KPI reports, class consumption, sales, attendance, salary, and campus performance data. Use for Excel/CSV/table analysis,异常核对,汇总,趋势,对账,or data-quality checks.
---

# Jingrui Data Analyst

Use this skill for spreadsheet and tabular analysis. Claude desktop may analyze pasted tables or uploaded files inside its sandbox. If the file is local-only and not uploaded, ask the user to upload it or ask Cursor/Codex to extract a redacted sample.

## Workflow

1. Identify the data shape: rows, columns, time range, campuses, people, and units.
2. Check completeness: missing values, duplicate rows, impossible numbers, inconsistent names.
3. Define metrics before calculating.
4. Separate observed facts from interpretation.
5. Give the smallest useful next action.

## Analysis Checklist

- Are date fields real event dates or processing dates?
- Are money values yuan, ten-thousand yuan, or percentages?
- Are campus names normalized?
- Are staff names duplicated or aliased?
- Are canceled/refunded/invalid records included?
- Are targets and actuals in the same unit?
- Are there hidden subtotals or merged cells?

## Output Template

1. **结论**
2. **数据范围**
3. **关键指标**
4. **异常**
5. **可能原因**
6. **需要补数/确认的字段**
7. **建议动作**
8. **可复用公式或 SQL/Python 伪代码**

## Safety

- Do not expose phone numbers, salary details, student identities, or private rosters in the final output.
- When sensitive records are present, aggregate or mask them.
- Do not invent missing numbers.
- If exact computation is impossible in Claude desktop, give a precise extraction request for Cursor/Codex.

