# workbench_audit 夹具

本工具**无输入 CSV**，扫描整个 AI 工作台 Markdown。

- **smoke_expectations.json：** smoke 脚本校验的必需输出与最低阈值
- 断链绝对条数随仓库变化，不作为硬编码断言

```bash
python3 脚本/audit_ai_workbench_links.py --output-dir 暂存/AI工作台巡检_$(date +%Y%m%d)
```
