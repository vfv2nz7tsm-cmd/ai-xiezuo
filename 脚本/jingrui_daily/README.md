# jingrui_daily · 本地日报工具

纯本地脚本，**不连接、不写入生产服务器**。供 Codex 或人工审阅后决定是否上线/发送。

---

## build_missing_lesson_sessions_packet.py

### 用途

根据缺 `lesson_sessions` 的教练日报清单，生成**催办包**：HTML 总报告、分校区/分教练 CSV、企微可复制话术。用于每月薪酬前催教练补课节明细，避免课时费按 0。

### 输入文件格式

**默认路径：** `~/Desktop/AI工作台/暂存/missing_lesson_sessions_input.csv`

| 字段 | 必填 | 说明 |
|------|------|------|
| campus | 是 | 校区全称，如 `一中校区` |
| name | 是 | 教练姓名 |
| role | 建议 | 固定 `coach` |
| report_date | 是 | `YYYY-MM-DD` |
| status | 建议 | 如 `missing_lesson_sessions` |
| missing_reason | 否 | 缺明细原因（导出脚本可填） |
| amended_url | 否 | 补填链接；空则脚本按日期生成 `jrsport.cn` 链接 |

**输入不存在时：** 自动生成 sample CSV（7 条）+ `暂存/missing_lesson_sessions_input.README.md`（含只读 SQL 说明），**不报错退出**。

**真实数据来源：** 生产只读导出 → 见下文 `export_missing_lesson_sessions_on_server.sh`。

### 输出目录

`~/Desktop/AI工作台/暂存/日报课节明细催办包_YYYYMMDD/`

| 文件 | 说明 |
|------|------|
| `report.html` | 缺失总数、校区/教练统计、优先催办名单、话术预览 |
| `messages.md` | 企微话术 Markdown 备份 |
| `缺明细_全量.csv` | 全部缺明细行 |
| `缺明细_按校区/<校区>.csv` | 按校区拆分 |
| `缺明细_按教练/<校区>_<姓名>.csv` | 按教练拆分 |

### 运行命令

```bash
cd ~/Desktop/AI工作台

# 默认输入 + 默认输出目录（按当天日期）
python3 脚本/jingrui_daily/build_missing_lesson_sessions_packet.py

# 指定输入与输出
python3 脚本/jingrui_daily/build_missing_lesson_sessions_packet.py \
  --input 暂存/missing_lesson_sessions_input.csv \
  --output-dir 暂存/日报课节明细催办包_20260701

# 语法检查
python3 -m py_compile 脚本/jingrui_daily/build_missing_lesson_sessions_packet.py

# 浏览器查看
open 暂存/日报课节明细催办包_$(date +%Y%m%d)/report.html
```

### 样例

| 项 | 值 |
|----|-----|
| 样例输入 | `暂存/missing_lesson_sessions_input.csv`（自动生成或已存在） |
| 样例产出 | `暂存/日报课节明细催办包_20260701/` |
| 样例指标 | 7 条缺失 · 3 校区 · 4 教练 |
| 操作清单 | `暂存/课节明细导出催办操作清单_管恩惠_20260701.html` |
| Smoke | `暂存/Cursor冲刺成果验收_20260701/run_cursor_tools_smoke.sh`（Tool 1） |

### 风险边界

- **只读本机 CSV**，不连库、不写生产。
- 话术含 `jrsport.cn/coach.html` 链接，**不含**手机号、薪酬金额。
- sample 仅 7 条，**不能**直接当 6 月真实催办名单（真实约 283 条量级，见 `agent_memory/progress.md`）。
- 发企微前须人工核对名单与月份。

### 不能做什么

- ❌ 不能自动连接 `81.70.174.77` 或读取生产 SQLite
- ❌ 不能修改教练日报、不能代填 `lesson_sessions`
- ❌ 不能自动发送企微消息
- ❌ 不能把完整教练名单或薪资写入 Obsidian / git

### 真实数据替换 sample

1. 管恩惠按操作清单在生产**只读**导出 CSV
2. `scp` 到 `暂存/missing_lesson_sessions_input.csv`
3. 重跑本脚本 → 核对 `report.html` 总量后再发话术

### 删除 / 回滚

```bash
rm -rf 暂存/日报课节明细催办包_YYYYMMDD
rm 暂存/missing_lesson_sessions_input.csv 暂存/missing_lesson_sessions_input.README.md  # 仅删 sample 时
```

### 业务背景

- 2026-06-27 核验：6 月教练日报 470 条中约 283 条缺 `lesson_sessions`
- 缺明细 → 课节课时费按 0，影响薪酬复核

---

## export_missing_lesson_sessions_on_server.sh

### 用途

在**生产机**上只读导出指定月份「缺 `lesson_sessions`」的教练日报 CSV，供本机 `build_missing_lesson_sessions_packet.py` 使用。

### 输入

| 参数 | 默认 | 说明 |
|------|------|------|
| `MONTH` | `2026-06` | `YYYY-MM` |
| 输出路径 | `/tmp/missing_lesson_sessions_${MONTH}.csv` | 第二参数可改 |

环境变量 `JINGRUI_REPORTS_DB` 可覆盖 DB 路径（默认 `/opt/jingrui-daily-v2/data/reports.sqlite3`）。

### 输出 CSV 字段

`campus,name,role,report_date,status,missing_reason`

### 运行命令

```bash
# 在生产 81.70.174.77 上（需运维授权）
bash export_missing_lesson_sessions_on_server.sh 2026-06 /tmp/missing_lesson_sessions_2026-06.csv

# 回传本机
scp root@81.70.174.77:/tmp/missing_lesson_sessions_2026-06.csv \
  ~/Desktop/AI工作台/暂存/missing_lesson_sessions_input.csv

# 本机生成催办包
python3 脚本/jingrui_daily/build_missing_lesson_sessions_packet.py
```

### 样例

脚本内 SQL 仅 `SELECT`；输出行数应与生产核验口径一致（6 月约 283 条缺明细，以当月导出为准）。

### 风险边界

- **仅 SELECT**；不写库、不重启 `daily-report.service`
- 须显式运维 / 老板授权后才能 SSH 执行
- 导出 CSV 含教练姓名，**勿**提交 git、勿贴进 OB 正文

### 不能做什么

- ❌ 不能在本机直接运行（无生产 DB 会失败）
- ❌ 不能修改日报 payload 或关闭异常
- ❌ 不能替代 `build_missing_lesson_sessions_packet.py`（只负责导出，不生成话术）

---

## 相关文档

- 总索引：`脚本/README.md`
- 验收总控台：`暂存/Cursor冲刺成果验收_20260701/report.html`
- 生产规约：`AGENTS.md` §2 鲸锐日报系统
