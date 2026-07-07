# 隐私扫描回归夹具

`test_mixed_phones.csv`：同行同时含脱敏号与完整号，用于验证 `scan_sensitive_outputs.py` 不会漏报。

```bash
python3 脚本/quality_gates/scan_sensitive_outputs.py --fixtures 脚本/fixtures/sensitive_scan
# 或跑全量门禁
bash 脚本/quality_gates/run_all_local_checks.sh
```

期望：至少 1 条 `full_phone` high（`139***`）。
