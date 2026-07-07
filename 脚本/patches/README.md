# patches · 本地 patch 生成器

在**本机**生成或应用 HTML/JS 补丁片段，再人工 scp 到生产或合并进 `鲸锐工作台/技术系统/01_日报系统/patches/`。

**不自动 SSH 写生产。**

---

## patch_common_localStorage.py

| 项 | 说明 |
|----|------|
| 用途 | `common.js`：`sessionStorage` → `localStorage`，保留 token 探测兼容 |
| 输出 | 打印或写入补丁后的 JS 片段 |
| 风险 | 本地生成；上生产前备份 `common.js` |

## patch_entry_fetch.py

| 项 | 说明 |
|----|------|
| 用途 | `entry.html` fetch 鉴权相关补丁 |
| 风险 | 本地；影响员工提报入口 |

## patch_backfill_public.py

| 项 | 说明 |
|----|------|
| 用途 | 补报/公开 backfill 相关路由或页面补丁 |
| 风险 | 本地 |

## patch_feishu_validate_20260604.py

| 项 | 说明 |
|----|------|
| 用途 | 教练/顾问/校长飞书页校验逻辑补丁（2026-06-04） |
| 风险 | 历史补丁；上线前对照当前生产是否已合并 |

---

## 使用方式

```bash
cd ~/Desktop/AI工作台
python3 脚本/patches/patch_common_localStorage.py   # 查看脚本内说明
# 将输出合并到目标文件 → diff 审阅 → scp 生产
```

## 风险边界

- 勿把含 token 逻辑的补丁提交到公开仓库
- 生产写入走 `jingrui_deploy/` 或手动 `cp *.bak` 回滚流程
