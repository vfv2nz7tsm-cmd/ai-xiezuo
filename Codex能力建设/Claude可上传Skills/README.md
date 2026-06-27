# Claude 可上传 Skills 第一批

生成日期：2026-06-21

## 结论

这批 ZIP 是给 Claude 桌面端 / 网页端 `Customize > Skills` 上传用的安全版 skills。它们不要求 Claude 访问本机 `~/.codex/skills`、`~/.ssh`、Keychain、Obsidian 原库或生产服务器。

上传目录：

`/Users/sardguo/Desktop/AI工作台/Codex能力建设/Claude可上传Skills/packages/`

## 上传顺序

建议先上传这 5 个：

1. `jingrui-briefing-writer.zip`
2. `jingrui-daily-review.zip`
3. `jingrui-marketing-campaign.zip`
4. `markdown-html-delivery.zip`
5. `obsidian-note-packager.zip`

再按需要上传：

6. `jingrui-data-analyst.zip`
7. `jingrui-xiaomai-readonly.zip`
8. `web-ppt-deck.zip`
9. `infographic-brief.zip`
10. `article-visual-planner.zip`

## 每个包的用途

| ZIP | 用途 |
|---|---|
| `jingrui-briefing-writer.zip` | 鲸锐业务方案、报告、复盘、计划、清单、会议材料 |
| `jingrui-daily-review.zip` | 日报系统/内部 SaaS 的方案审查、生产边界、部署风险判断 |
| `jingrui-xiaomai-readonly.zip` | 小麦 API 只读分析、字段口径、分页、时间筛选、课耗/订单核对 |
| `jingrui-marketing-campaign.zip` | 招生、私域、转介绍、活动、短视频、朋友圈/社群文案 |
| `jingrui-data-analyst.zip` | 表格、Excel、KPI、校区经营数据、异常核对、对账 |
| `obsidian-note-packager.zip` | 生成可导入 Obsidian 的安全 Markdown 摘要和索引建议 |
| `markdown-html-delivery.zip` | Markdown/结构化内容转单文件 HTML 交付物 |
| `web-ppt-deck.zip` | 单文件横向网页 PPT / 分享材料 |
| `infographic-brief.zip` | 信息图、长图、视觉 brief、图片生成 prompt |
| `article-visual-planner.zip` | 文章配图、封面图、公众号/小红书图文视觉规划 |

## Claude 里怎么用

上传后可以直接说：

```text
使用 jingrui-briefing-writer skill，帮我把下面内容整理成一份执行方案。
```

```text
使用 markdown-html-delivery skill，把这份方案做成浏览器可打开的单文件 HTML。
```

```text
使用 jingrui-daily-review skill，审查 Cursor 这份日报系统改动方案有没有生产风险。
```

## 边界

- 这些包是 Claude 沙箱友好版，不会让 Claude 自动获得本机文件权限。
- 需要 SSH、部署、生产写操作、读取本地 Obsidian 原库时，仍走 Cursor / Codex / 终端 Claude Code。
- 不上传密钥、token、webhook、私钥、学员名单、薪资明细。
- 如果 Claude 说无法直接读取本机路径，这是正常边界；让它基于上传文件或用户粘贴内容分析即可。

## 校验

已校验：

- 每个 ZIP 只有一个顶层 skill 文件夹。
- 每个 skill 文件夹包含 `SKILL.md`。
- `SKILL.md` frontmatter 包含 `name` 和 `description`。
- 未发现私钥、真实 token、API key、webhook 字面值。

