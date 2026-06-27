# WorkBuddy-Codex 能力对照与增强清单

生成日期：2026-05-12

## 一、当前判断

WorkBuddy 是郭仲奇长期业务记忆和本地资料中枢，Codex 是开发、文档生成、数据处理、浏览器自动化和视频生成执行中枢。

以后处理鲸锐体育相关任务时，优先按这个顺序工作：

1. 先查 WorkBuddy 记忆：`~/.workbuddy/USER.md`、`~/.workbuddy/IDENTITY.md`、`~/.workbuddy/memory/`
2. 再查外置硬盘业务资料：`/Volumes/Lexar2T/workbuddy/`
3. 涉及日报系统，优先查：`/Volumes/Lexar2T/workbuddy/技术系统/鲸锐体育日报系统_技术文档.md`
4. 需要落地执行时，再调用 Codex 当前 skills、插件、脚本和终端工具

## 二、WorkBuddy 侧能力重点

WorkBuddy 已发现 143 个技能目录，重点能力如下：

| 能力类别 | WorkBuddy 代表技能 | 使用场景 |
|---|---|---|
| 自我成长 | `self-improving`、`capability-evolver` | 纠错沉淀、反思、长期能力迭代 |
| 记忆迁移 | `OpenClaw记忆迁移`、`memory-manager`、`elite-longterm-memory` | 迁移 OpenClaw/WorkBuddy 记忆、保留用户偏好 |
| 本地私有数据 | `local-data-ai`、`system-data-intelligence` | 本地文件、私密资料、离线处理 |
| 数据分析 | `data-analyst`、`Excel 文件处理`、`excel-xlsx` | Excel、CSV、经营数据、报表 |
| 文档生成 | `Word 文档生成`、`PDF 文档生成`、`PPT 演示文稿` | 方案、合同、汇报材料、PPT |
| 营销增长 | `营销技能库`、`copywriting`、`市场调研`、`seo-ops` | 营销战役、私域、SEO、广告、文案 |
| 中国工具链 | `腾讯文档`、`腾讯会议`、`腾讯云COS`、`百度网盘`、`企业微信套件`、`飞书套件` | 国内办公、云存储、消息推送 |
| 浏览器自动化 | `playwright-mcp`、`playwright-scraper-skill`、`agent-browser` | 网页抓取、表单、截图、自动操作 |

## 三、Codex 当前强项

| 能力类别 | Codex 当前可用能力 | 使用场景 |
|---|---|---|
| 代码开发 | 终端、文件编辑、测试、GitHub 技能 | 修系统、改脚本、查 bug、发 PR |
| Excel/表格 | `spreadsheets`、`data-analysis`、`Excel Analysis` | 读写 xlsx、透视表、图表、统计 |
| Word/PDF/PPT | `documents`、`pdf`、`presentations` | 高质量文档、PDF 视觉校验、PPT 制作 |
| 浏览器验证 | `playwright` | 前端页面、截图、交互验证 |
| OpenAI 开发 | `openai-docs`、`OpenAI Developers` | OpenAI API、Agents SDK、ChatGPT Apps |
| 图片生成 | `imagegen` | 营销视觉、配图、海报素材 |
| 视频生成 | `HyperFrames` | HTML/CSS/GSAP 手搓视频、网站转视频、旁白字幕 |

## 四、需要补强的能力

### 1. 业务资料优先

后续所有鲸锐体育任务，不先空想方案。先查外置硬盘已有资料。

重点目录：

- `/Volumes/Lexar2T/workbuddy/鲸锐体育数据/价格体系/`
- `/Volumes/Lexar2T/workbuddy/鲸锐体育数据/薪资制度/`
- `/Volumes/Lexar2T/workbuddy/鲸锐体育数据/文档方案/`
- `/Volumes/Lexar2T/workbuddy/鲸锐体育数据/报表/`
- `/Volumes/Lexar2T/workbuddy/鲸锐体育数据/HR/`
- `/Volumes/Lexar2T/workbuddy/鲸锐体育数据/合同/`
- `/Volumes/Lexar2T/workbuddy/鲸锐体育数据/宣传/`
- `/Volumes/Lexar2T/workbuddy/篮球/营销战役团队/`
- `/Volumes/Lexar2T/workbuddy/篮球/私域运营/`
- `/Volumes/Lexar2T/workbuddy/技术系统/`

### 2. 日报系统能力

日报系统以这份文档为主：

`/Volumes/Lexar2T/workbuddy/技术系统/鲸锐体育日报系统_技术文档.md`

关键事实：

- 生产服务：`81.70.174.77:8898`
- 当前正式系统：`/opt/daily-report`
- v2 并行系统：`/opt/jingrui-daily-v2`，端口 `8899`
- 本地汇总脚本：`/Users/sardguo/.workbuddy/scripts/daily_report_automation.py`
- 数据口径：人工填报为准，小麦 API 只做月度核对
- token：优先使用 Header `Authorization: Bearer ...`，避免 URL 泄露

### 3. 经营分析能力

涉及运营、薪酬、校区利润、月度目标、日报、工资表时：

1. 先定位 Excel/日报/目标责任书源文件
2. 再做聚合、校验、异常提示
3. 输出必须包含结论、问题、行动项
4. 数字不要凭空补，缺数据就标注缺口

### 4. 中国办公链路

涉及企微、飞书、腾讯文档、百度网盘、WPS、腾讯云，优先查 WorkBuddy 技能或本地配置，不直接套用海外工具假设。

## 五、HyperFrames 视频能力：必须加入

HyperFrames 以后作为 Codex 的重点新增能力使用。

### 使用场景

以下任务默认优先考虑 HyperFrames：

- 宣传片
- 活动预热视频
- 短视频广告
- 产品/课程介绍视频
- 网站转视频
- 招生营销视频
- 数据汇报动态视频
- 带字幕、旁白、转场、动效的视频
- 把鲸锐体育现有 PPT、宣传册、网页、日报数据做成视频

### 工作方式

HyperFrames 的核心不是传统剪辑，而是：

1. 用 HTML/CSS 构建画面
2. 用 GSAP 写动效
3. 用 HyperFrames CLI 做 lint、inspect、preview、render
4. 输出可预览 Studio 链接或 MP4

### 必须遵守的流程

做视频时按这个流程：

1. 明确视频目标、比例、时长、受众
2. 写 `DESIGN.md`：颜色、字体、风格、禁忌
3. 写 `SCRIPT.md`：旁白或字幕脚本
4. 写 `STORYBOARD.md`：逐镜头节奏、画面、动效、转场
5. 生成或整理素材：图片、Logo、音频、截图、数据图
6. 用 HyperFrames 写 HTML composition
7. 运行 `npx hyperframes lint`
8. 运行 `npx hyperframes inspect`
9. 启动 `npx hyperframes preview`
10. 用户确认后再 render MP4

### 关键规则

- 不能用默认配色，必须先定义视觉风格
- 多场景必须有转场，不能硬切
- 每个场景元素必须有入场动画
- 先做静态布局，再加动画
- 视频元素必须 `muted playsinline`，音频单独放 `<audio>`
- 不用 `Math.random()`、`Date.now()` 这类不稳定逻辑
- 不用无限循环 `repeat: -1`
- 输出前必须 lint 和 inspect

### 鲸锐体育可直接落地的视频方向

| 视频类型 | 用途 | 推荐比例 | 推荐时长 |
|---|---|---:|---:|
| 中海店开业预热视频 | 私域群、朋友圈、视频号 | 1080x1920 | 15-30 秒 |
| 5月指标冲刺短片 | 内部动员、管理层汇报 | 1920x1080 | 30-60 秒 |
| NYBO 赛事宣传片 | 招商、家长传播 | 1920x1080/1080x1920 | 30-60 秒 |
| 日报数据动态战报 | 每晚企微群推送升级 | 1080x1920 | 10-20 秒 |
| 校区介绍视频 | 招生转化、顾问跟进 | 1080x1920 | 20-45 秒 |
| 教练/校长荣誉榜 | 团队激励 | 1080x1920 | 10-20 秒 |

## 六、以后我的执行规则

1. 用户问业务问题：先查 Lexar2T，再回答。
2. 用户问日报系统：先查技术文档和当前脚本，再动手。
3. 用户要方案：输出可执行版本，不写空话。
4. 用户要数据分析：先验数据质量，再给结论。
5. 用户要视频、宣传、营销内容：优先考虑 HyperFrames。
6. 用户纠正我：按 WorkBuddy `self-improving` 规则吸收，不重复犯。
7. 涉及文件输出：优先放到用户指定目录；未指定时放当前 Codex 工作目录。

## 七、下一步建议

优先建立 3 个可复用模板：

1. `鲸锐体育日报动态战报 HyperFrames 模板`
2. `鲸锐体育营销短视频 HyperFrames 模板`
3. `鲸锐体育经营分析报告模板`

这样以后不是每次从零开始，而是直接套业务数据、图片和脚本生成。
