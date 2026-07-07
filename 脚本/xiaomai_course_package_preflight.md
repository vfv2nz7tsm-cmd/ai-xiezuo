# xiaomai_course_package_preflight.py · 使用说明

> 脚本路径：`脚本/xiaomai_course_package_preflight.py`  
> **只读本地** Excel/CSV，不写生产、不上传小麦后台。

---

## 用途

小麦「学员报读课程」导出文件在**导入生产课包快照前**做预检：

- 列名识别与归一化（与 `import_course_inventory.py` 对齐）
- 校区白名单（10 校经营口径 + 8 校课包导出口径）
- 重复行、节数逻辑（消耗 vs 购买+赠送+退转）、有效期
- 姓名/手机号缺失率统计
- 输出 HTML 报告 + 告警 CSV + 归一化预览 CSV

**通过预检 ≠ 自动导入**；导入仍走生产 `upload_course_packages.sh`（须运维授权）。

---

## 输入文件格式

**支持：** `.xlsx` / `.xlsm` / `.csv`（UTF-8 / UTF-8-sig）

**常用列名（自动映射）：**

| 中文列名 | 内部字段 |
|----------|----------|
| 学员姓名 | student_name |
| 手机号 / 家长手机 | phone |
| 课程名称 | course_name |
| 购买数量 / 购买课时 | purchased_qty |
| 赠送数量 / 赠送课时 | gifted_qty |
| 消耗数量 / 消耗课时 | consumed_qty |
| 退转数量 | transferred_qty |
| 剩余数量 / 剩余课时 | sheet_remaining_qty |
| 剩余课消金额 | remaining_amount |
| 到期时间 / 有效期 / 有效期至 | expire_date |
| 校区 | campus |

**校区推断：** 优先表内「校区」列；否则从**文件名**匹配（如 `一中课包.xlsx` → `一中校区`）。

**样例生成（无真实文件时）：**

```bash
python3 脚本/xiaomai_course_package_preflight.py --generate-sample
```

会在输出目录生成 `sample_course_packages.csv`（含故意 error/warn 行）并自动预检。

---

## 输出目录

默认：`~/Desktop/AI工作台/暂存/小麦课包预检_YYYYMMDD/`

| 文件 | 说明 |
|------|------|
| `preflight_report.html` | KPI、告警汇总、逐行问题表 |
| `warnings.csv` | severity, category, row_index, field, detail, value_hint |
| `normalized_preview.csv` | 列归一化后的预览（便于对照导入脚本） |
| `sample_course_packages.csv` | 仅 `--generate-sample` 时生成 |

**退出码：**

| code | 条件 |
|------|------|
| 0 | 默认：报告已生成（即使有 error 告警） |
| 2 | `--strict` 且存在 **error** 级告警 |

```bash
# 默认：CI/smoke 友好，有 error 仍 exit 0
python3 脚本/xiaomai_course_package_preflight.py --generate-sample

# 严格：有 error 时 exit 2（适合门禁）
python3 脚本/xiaomai_course_package_preflight.py --generate-sample --strict
```

---

## 运行命令

```bash
cd ~/Desktop/AI工作台

# 真实校区导出
python3 脚本/xiaomai_course_package_preflight.py \
  --input ~/Downloads/一中校区_课包.csv \
  --out 暂存/小麦课包预检_20260701/

# 样例演练（离线验证流程）
python3 脚本/xiaomai_course_package_preflight.py \
  --generate-sample \
  --out 暂存/小麦课包预检_20260701/

open 暂存/小麦课包预检_$(date +%Y%m%d)/preflight_report.html
```

**每月 8 校区建议：**

```bash
for f in ~/Downloads/小麦课包_202607/*.csv; do
  campus=$(basename "$f" .csv)
  python3 脚本/xiaomai_course_package_preflight.py -i "$f" -o "暂存/小麦课包预检_${campus}_$(date +%Y%m%d)/" || true
done
```

（`|| true` 因 error 时 exit 2，报告仍要人工打开。）

---

## 样例

| 项 | 参考值（sample） |
|----|------------------|
| 行数 | 5 |
| error / warn / info | 1 / 3 / 2 |
| 手机缺失率 | 20% |
| 典型 error | 校区 `未知校区X` 不在白名单 |
| 典型 warn | 消耗 > 购买+赠送（李四暑假集训） |
| 样例目录 | `暂存/小麦课包预检_20260701/` |

**校区白名单（摘要）：**

- 10 校：`一中`…`吴忠金塔`（见脚本 `ALL_TEN_CAMPUSES`）
- 8 校课包导出：`吴忠校区` 等（见 `EXPORT_EIGHT_CAMPUSES`）

别名配置（可选）：`~/Desktop/鲸锐工作台/技术系统/05_小麦并轨对接/config/campus_aliases.json`

---

## 风险边界

- **只读本机文件**；不调用小麦 API、不写 `81.70.174.77`。
- 报告与 CSV 中**手机号脱敏**；完整号码勿贴进 OB / git。
- `info` 级「核算差」在退转课包场景可能为正常现象，须业务判断。
- 课包快照为**估算口径**，非官方学员余额（见 AGENTS.md §3）。

---

## 不能做什么

- ❌ 不能替代小麦后台导出（无 API 全自动）
- ❌ 不能执行 `upload_course_packages.sh` 或写生产 SQLite
- ❌ 不能修复 Excel 源文件（只报告问题）
- ❌ 不能把含学员姓名的 preview CSV 提交到公开仓库

---

## 相关

- 小麦并轨交接：`~/Desktop/鲸锐工作台/技术系统/05_小麦并轨对接/`
- 总索引：`脚本/README.md`
- 验收 Smoke：`暂存/Cursor冲刺成果验收_20260701/run_cursor_tools_smoke.sh`（Tool 4）
