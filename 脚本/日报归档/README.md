# 日报归档 · 生产月度留档

在**生产服务器** `81.70.174.77` 运行，归档 `reports.sqlite3` 月度快照到 `archives/`。

---

## monthly_archive.sh

| 项 | 说明 |
|----|------|
| 用途 | 按月导出日报库快照 + 配置备份 |
| 输入 | 可选 `YYYY-MM`；`--backfill` 补齐历史 |
| 输出 | `$BASE_DIR/archives/`、`logs/monthly_archive.log` |
| 运行 | 生产：`bash /opt/jingrui-daily-v2/tools/monthly_archive.sh` |
| 风险 | **读生产 DB**；写归档目录；不写业务表 |

## pull_monthly_archive.sh

| 项 | 说明 |
|----|------|
| 用途 | 从生产拉取归档到本机（scp/rsync 类） |
| 风险 | 需 SSH；归档含经营数据，本地妥善保管 |

## systemd / launchd

| 文件 | 说明 |
|------|------|
| `jingrui-daily-monthly-archive.service` | systemd 单元（生产） |
| `jingrui-daily-monthly-archive.timer` | 定时触发 |
| `com.jingrui.daily-archive-pull.plist` | Mac 侧拉取定时（可选） |

---

## 风险边界

- 归档含校区营收/课消等敏感数据，勿进 git
- 与 `tools/smoke_test.sh` 无关；勿与 `quality/scan` 等写库巡检混跑
