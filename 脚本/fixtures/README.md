# 脚本/fixtures · 回归测试夹具

> **真源在此。** 各工具默认 sample 优先读本目录；**产出仍写 `暂存/`**。

| 子目录 | 工具 | 主输入文件 |
|--------|------|------------|
| `lesson_sessions/` | 课节明细催办包 | `missing_lesson_sessions_input.csv` |
| `workbench_audit/` | 断链巡检 | 无（`smoke_expectations.json` 为 smoke 期望） |
| `short_video/` | 短视频周报录入 | `input_accounts.csv` |
| `xiaomai_course_package/` | 小麦课包预检 | `sample_course_packages.csv` |
| `salary_ui/` | 薪酬 UI 补丁 | `DESIGN.md` + `patch_notes.md` + `salary_lesson_detail_mock.html` |
| `sensitive_scan/` | 质量门禁隐私扫描 | `test_mixed_phones.csv`（脱敏+完整号同行） |

## 原则

- 夹具为**脱敏样例**：无真实手机号、无薪资明细、无密钥。
- 真实业务数据仍放 `暂存/` 或 `~/Desktop/鲸锐工作台/`，用 `--input` 显式指定。
- Smoke：`bash 暂存/Cursor冲刺成果验收_20260701/run_cursor_tools_smoke.sh`

## 刷新夹具

```bash
# 小麦：从脚本逻辑重新生成 fixture（手机号已脱敏）
python3 脚本/xiaomai_course_package_preflight.py --generate-sample

# 课节/短视频：编辑本目录 CSV 后跑 smoke 验证
```
