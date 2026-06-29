# 日报归档脚本

用于鲸锐日报系统的月度留档：生产端按月导出日报 JSON、SQLite 备份和 manifest，本地端再拉取归档副本。

## 口径与路径

| 项 | 当前口径 |
|----|----------|
| 生产源 | `81.70.174.77:/opt/jingrui-daily-v2` |
| 服务 | `daily-report.service`，端口 `8898` |
| 日报库 | `/opt/jingrui-daily-v2/data/reports.sqlite3` |
| 生产归档目录 | `/opt/jingrui-daily-v2/archives/YYYY-MM/` |
| 桌面文档真源 | `~/Desktop/AI工作台/脚本/日报归档/` |
| 业务留档建议 | `~/Desktop/鲸锐工作台/数据/日报历史/YYYY-MM/` |
| Lexar2T | 只作离线备份或历史拉取目标，不作为真源 |

业务数据口径以日报为经营真值；小麦 API 只读同步、核对，不替代日报月度留档。

## 文件用途

| 文件 | 用途 |
|------|------|
| `monthly_archive.sh` | 生产端执行；归档上月、指定月份或全量补齐 |
| `jingrui-daily-monthly-archive.service` | systemd oneshot，调用生产 `tools/monthly_archive.sh` |
| `jingrui-daily-monthly-archive.timer` | 每月 1 日 03:10 触发上月归档 |
| `pull_monthly_archive.sh` | Mac 端执行；从生产 `archives/` 拉取到本地目录并生成 `index.json` |
| `com.jingrui.daily-archive-pull.plist` | launchd 示例；每月 2 日 10:00 拉取 |
| `logs/` | 本地拉取日志样例，不作为生产状态依据 |

## 常用操作

### 1. 生产端手动归档

```sh
ssh root@81.70.174.77
cd /opt/jingrui-daily-v2
bash tools/monthly_archive.sh          # 归档上一个月
bash tools/monthly_archive.sh 2026-05  # 归档指定月份
bash tools/monthly_archive.sh --backfill
```

执行前先确认：

```sh
systemctl status daily-report --no-pager -l
curl -sS http://127.0.0.1:8898/health
```

### 2. 查看生产定时器

```sh
systemctl status jingrui-daily-monthly-archive.timer --no-pager -l
journalctl -u jingrui-daily-monthly-archive.service --no-pager -n 100
```

### 3. Mac 端拉取归档

脚本当前默认拉到 Lexar2T：

```sh
bash ~/Desktop/AI工作台/脚本/日报归档/pull_monthly_archive.sh
bash ~/Desktop/AI工作台/脚本/日报归档/pull_monthly_archive.sh 2026-05
```

若要落到桌面业务真源，执行时显式指定：

```sh
JINGRUI_LOCAL_ARCHIVE="$HOME/Desktop/鲸锐工作台/数据/日报历史" \
  bash ~/Desktop/AI工作台/脚本/日报归档/pull_monthly_archive.sh
```

## 验证方式

- 生产：检查 `/opt/jingrui-daily-v2/archives/YYYY-MM/manifest.json` 是否存在。
- SQLite：查看归档目录内 `sqlite_quick_check.txt`，期望为 `ok`。
- 本地：检查 `index.json` 是否包含目标月份和 `reports_count`。
- 抽查：比对 `reports.json` 条数与 `manifest.json` 的 `reports_count`。

## 常见踩坑

- `monthly_archive.sh` 中 `/api/goals` 仍有 `?token=` 访问方式；2026-06-23 后线上入口已改为 `jr_session` Cookie/企微 session，归档脚本的 goals 拉取鉴权需待核实。
- `pull_monthly_archive.sh` 默认 `JINGRUI_LOCAL_ARCHIVE=/Volumes/Lexar2T/鲸锐体育/数据/日报历史`；按当前规约，桌面 `~/Desktop/鲸锐工作台/数据/日报历史` 才应作为业务留档真源。
- `com.jingrui.daily-archive-pull.plist` 仍写 Lexar 脚本路径，若迁回桌面执行，需要同步改 plist 的 `ProgramArguments` 和日志路径。
- 生产归档是写动作；补跑、覆盖或清理归档前必须确认目标月份和回滚方式。
- 凭证字段只允许出现在生产 secure/config 内，归档副本必须保留脱敏版本，不回显 webhook、token 或密钥。
