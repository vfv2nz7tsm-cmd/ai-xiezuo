# quality_gates · Cursor 冲刺本地质量门禁

只读本地检查：**不 ssh、不部署、不删源文件**。

## 一键执行

```bash
cd /Users/sardguo/Desktop/AI工作台
bash 脚本/quality_gates/run_all_local_checks.sh
```

## 步骤

| # | 步骤 | 说明 |
|---|------|------|
| 1 | `py_compile` | 本轮新增 Python 脚本语法检查 |
| 2 | `smoke_v2` | `暂存/Cursor冲刺成果验收_20260701/run_cursor_tools_smoke.sh` |
| 3 | `sensitive_scan` | 隐私/密钥/完整手机号扫描 |
| 4 | `html_check` | HTML 交付物结构检查 |

## 脚本

| 文件 | 用途 |
|------|------|
| `run_all_local_checks.sh` | 串联上述四步并生成总报告 |
| `scan_sensitive_outputs.py` | 扫 `暂存/Cursor*` 产物 + `脚本/fixtures/` |
| `check_html_deliverables.py` | 检查本轮 report/checklist/工具入口页 |

## 输出目录

`暂存/Cursor质量门禁_20260701/`

| 文件 | 内容 |
|------|------|
| `report.html` | 总控报告（浏览器打开） |
| `quality_summary.md` | Markdown 摘要 |
| `issues.csv` | 合并问题清单 |
| `sensitive_scan.csv` | 隐私扫描明细 |
| `sensitive_scan_report.html` | 隐私扫描 HTML |
| `html_check.csv` | HTML 检查明细 |
| `run_all.log` | 完整日志 |

## 规则说明

### 敏感扫描

- **范围**：`暂存/` 下 Cursor 冲刺相关目录 + `脚本/fixtures/`
- **拦截**：API key、Bearer token、webhook URL、完整手机号、身份证样式、薪酬 JSON 载荷
- **降噪**：规约说明句中的「不得含 token/webhook」等不记为泄露
- **fixtures** 已脱敏；若 `暂存/` 旧 sample 含完整手机号会记为 **high**（只报告不自动删）

### HTML 检查

- **business** 类（课节/巡检/短视频/小麦/salary mock）：必须有 title/h1、无 file:// 外链
- **local_nav** 类（总控台/工具入口/checklist）：允许 `file://` 指向本工作区

## 边界

- 不读取真实薪资 JSON、生产密钥
- 不自动改业务文档
- 发现问题只写入 CSV/HTML，由人工决定是否清理旧 sample
