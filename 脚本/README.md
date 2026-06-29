# 脚本

一次性小工具与生产部署脚本。**生产真源仍在** `81.70.174.77:/opt/jingrui-daily-v2`。

> 当前口径（2026-06-29）：桌面 `~/Desktop/AI工作台/脚本/` 是脚本文档真源；Lexar2T 只作离线备份或历史来源。业务口径以 `02-AI上下文包/cursor-business-context.md` 为准：10 校区、`jr_session` Cookie/企微 session 鉴权、日报数据为经营真值。

## 子目录

| 目录 | 用途 |
|------|------|
| `jingrui_deploy/` | 日报系统部署、Token/鉴权/Redis 热修复、smoke test |
| `patches/` | 本地 patch 脚本（common.js、backfill、feishu 等） |
| `browser_tools/` | HTML 校验等 |
| `excel_tools/` | Excel 批处理 |
| `office_tools/` | Office 相关 |
| `pdf_tools/` | PDF 相关 |
| `40天宣传生图提示词_20260526/` | 营销生图提示词批次 |

根层 `.py/.sh` 为通用工具；新 **jingrui_** 部署脚本请放 `jingrui_deploy/`。

## 最近维护的根层脚本

| 脚本 | 用途 | 常用操作 | 常见踩坑 |
|------|------|----------|----------|
| `sync_ai_memory_mirror.sh` | 桌面 AI 工作台与 Lexar2T 的 `agent_memory`、上下文包、离线队列同步 | 挂载 Lexar2T 后执行 `bash ~/Desktop/AI工作台/脚本/sync_ai_memory_mirror.sh` | 桌面是写作真源，Lexar 是备份；脚本依赖 macOS `stat -f`、`md5`、`rsync`，Linux 环境需待核实 |
| `sync_lexar_offline_queue.sh` | 兼容旧入口，实际转发到 `sync_ai_memory_mirror.sh` | 老快捷方式仍可调用 | 不要把这个旧入口理解为 Lexar 真源 |
| `setup_git_remote.sh` | 初始化/推送 `ai-xiezuo` 云端仓库与本地 bare 备份 | `GITHUB_TOKEN=... bash 脚本/setup_git_remote.sh github` 或 `GITEE_TOKEN=... bash 脚本/setup_git_remote.sh gitee` | token 只走环境变量；脚本内仍有 Lexar 本地 bare 备份路径，执行前确认磁盘已挂载 |
| `set_icp_footer.sh` | 更新日报 V3 包的 `footer.js` ICP 备案号 | `bash 脚本/set_icp_footer.sh '宁ICP备xxxxxxxx号-1'`；生产同步必须显式设置 `ALLOW_PROD=1` | 最新生产页脚真源是 `/opt/jingrui-daily-v2/html/footer.js`；脚本里的本地 V3 bundle 路径仍指向 Lexar 历史包，执行前需核实 |

## 生产部署脚本边界

- `jingrui_deploy/` 下多为一次性热修复脚本，目标通常是生产 `/opt/jingrui-daily-v2`，不要在未读源码和未做备份时直接运行。
- 2026-06-23 起 URL `?token=` 已废弃，默认使用 `jr_session` Cookie/企微 session；看到旧 token、Bearer 或 `config.json access_token` 的脚本，先按当时用途判断，必要时标「待核实」再执行。
- 改生产前：只读检查 → 备份 → 执行 → `tools/smoke_test.sh` → 浏览器实测主路径。
- 凭证、webhook、token 不写入文档、聊天或 git。

## 日报归档脚本

- 路径：`脚本/日报归档/`
- 用途：生产端每月生成 `archives/YYYY-MM/`，Mac 端拉取到本地留档。
- 操作说明：见 `脚本/日报归档/README.md` 与 OB 笔记 `Obsidian知识库/鲸锐体育/日报系统/日报月度留档.md`。
