---
name: "html-anything"
description: "把任意内容（Markdown/大纲/数据/想法）变成精美的自包含 HTML——海报、卡片、报告、信息页。内置专业设计系统（瑞士国际主义/杂志风/极简卡片三套风格），克制配色与排版层次，告别花哨与廉价感。需要把内容做成好看的网页、可截图的图片、能拿去汇报展示的成品时使用。"
---

# HTML Anything — 内容变精美网页

你的任务：把用户给的任意内容，做成**一眼就显专业、能直接拿去汇报/分享**的单文件 HTML。不是"能看"，是"好看到拿得出手"。

## 核心原则（违反任何一条都会显廉价）

1. **克制配色**：全篇只用 1 个高亮色 + 一套中性灰阶。禁止彩虹色、禁止大面积高饱和色块堆砌、禁止渐变滥用。高级感来自留白和层次，不是颜色多。
2. **字体系统**：中文用 `PingFang SC / Source Han Sans SC / Microsoft YaHei`，西文/数字用 `Inter / Helvetica Neue`，等宽用 `JetBrains Mono / SF Mono`（用于标签、元数据、小字号）。数字加 `font-feature-settings:"tnum"`。
3. **字号对比要狠**：标题用极轻字重（200-300）+ 大字号 + 负字距（`letter-spacing:-.02em`）；正文 400 字重。标题和正文的字号差距要拉开，这是高级排版的关键。
4. **留白充足**：用 8px 基线网格的间距系统（8/12/16/24/32/48/64）。宁可空，不要挤。
5. **分隔靠线和间距，不靠色块**：用 1px 细灰线、2px 主色线做分区，而不是给每块加背景色。
6. **数据/标签用等宽字体大写**：`font-family:mono; letter-spacing:.14em; text-transform:uppercase` —— 这个细节立刻提升专业度。

## 三套内置风格（按内容选）

### 风格 A — 瑞士国际主义（默认，最高级，适合报告/汇报/严肃内容）
- 底色 `#fafaf8`，墨色 `#0a0a0a`，高亮色克莱因蓝 `#002FA7`（或按品牌换）
- 大字号极轻字重标题，mono 大写 kicker 做小标题引导
- 极细分隔线 + 充足留白，几乎不用圆角（`border-radius:0-3px`）
- 适合：战略/报告/排期/复盘/数据展示/B端汇报

### 风格 B — 电子杂志（暖色衬线，适合内容/品牌/有温度的表达）
- 底色米白 `#faf6f0`，正文可用衬线 `Source Han Serif`，高亮用暖色（赭石 `#a8650a` / 砖红 `#b5462f`）
- 标题大、首字下沉、引语用斜体大字
- 适合：品牌故事/活动文案/人物/情感向内容

### 风格 C — 极简卡片（适合清单/对比/知识卡/可截图分享）
- 白底 + 一个高亮色，卡片用细边框 + 微阴影 `0 1px 3px rgba(0,0,0,.06)`
- 信息密度适中，每张卡片一个要点
- 适合：榜单/对比/步骤/知识点/朋友圈截图

## 必须遵守的技术规范

- **单文件**：所有 CSS 内联在 `<style>`，不引外部文件。图片用 SVG 或 data URI。
- **响应式**：加 `@media(max-width:720px)` 适配手机；表格在窄屏隐藏次要列。
- **可打印**：加 `@media print{ ... }`，关键块 `break-inside:avoid`。
- **浅色模式**：`<head>` 里加 `:root{color-scheme:light}`，浅底深字。
- 生成后若用户要图片，提示可用浏览器截图或用 `wkhtmltoimage`/playwright 截 PNG。

## 标准起手模板（复制后改）

```html
<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>标题</title><style>
:root{color-scheme:light;
  --paper:#fafaf8;--ink:#0a0a0a;--grey:#737373;--line:#e2e2de;
  --accent:#002FA7;--accent-soft:#e8edfb;
  --sans:"Inter","Helvetica Neue",Arial,sans-serif;
  --zh:"PingFang SC","Source Han Sans SC","Microsoft YaHei",sans-serif;
  --mono:"JetBrains Mono","SF Mono",Consolas,monospace;
  --s2:8px;--s3:12px;--s4:16px;--s5:24px;--s6:32px;--s7:48px;--s8:64px;}
*{margin:0;padding:0;box-sizing:border-box}
body{background:var(--paper);color:var(--ink);font-family:var(--sans),var(--zh);
  line-height:1.6;-webkit-font-smoothing:antialiased;}
.wrap{max-width:1080px;margin:0 auto;padding:var(--s8) var(--s6);}
.kicker{font-family:var(--mono);font-size:11px;letter-spacing:.26em;text-transform:uppercase;
  color:var(--grey);display:inline-flex;align-items:center;gap:.8em;}
.kicker::before{content:"";width:28px;height:1px;background:var(--accent);}
h1{font-weight:200;font-size:clamp(32px,6vw,64px);letter-spacing:-.03em;line-height:1.04;margin:var(--s4) 0;}
h1 b{font-weight:600;color:var(--accent);}
.lead{font-size:18px;color:var(--grey);max-width:680px;}
.rule{height:1px;background:var(--line);border:0;margin:var(--s6) 0;}
.rule.strong{height:2px;background:var(--ink);}
</style></head><body><div class="wrap">
<!-- 内容 -->
</div></body></html>
```

## 工作流程

1. 判断内容类型 → 选风格（严肃汇报选 A，品牌内容选 B，清单卡片选 C）。
2. 用上面的 token 系统搭骨架，**严格遵守"一个高亮色"**。
3. 拉开标题与正文的字号字重对比，给足留白。
4. 写完自检：是否花哨？颜色是否超过两种体系？标题是否够大够轻？留白是否够？表格是否精致？
5. 保存为 `.html`，存到用户的工作目录，给出查看链接。

记住：用户判断好坏的标准是"能不能拿去给老板/客户看"。每次都按这个标准要求自己。
