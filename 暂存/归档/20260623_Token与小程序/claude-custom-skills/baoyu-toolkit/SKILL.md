---
name: "baoyu-toolkit"
description: "内容视觉包装工具箱——把内容做成封面图、流程结构图、信息图、数据图表等精美 HTML 视觉化。需要把文字/数据/流程做成一图看懂的视觉化图表、信息图、封面、结构图时使用。"
---

# Baoyu Toolkit — 内容视觉包装工具箱

把内容做成各类**精美视觉化图表**的工具箱。核心标准：克制、专业、一图看懂，不做花哨廉价的"PPT素材感"图。

## 通用设计铁律（所有图表共用，决定档次）

- **一个高亮色 + 中性灰阶**。图表多色时用"低饱和、同明度"的一组色，禁止高饱和彩虹色。
- 中文 `PingFang SC`，西文/数字 `Inter`，标签/数值用等宽 `JetBrains Mono` 大写带字距；数字加 `font-feature-settings:"tnum"`。
- 标题极轻字重（200-300）+ 大字号 + 负字距；正文 400。
- 8px 基线间距系统（8/12/16/24/32/48/64）；留白充足。
- 单文件 HTML、CSS 内联、`:root{color-scheme:light}`、响应式、`@media print` 可打印。
- 高级感来自**留白、对齐、层次**，不是颜色和装饰。

## 四类产出 + 配方

### 1. 封面图（文章头图 / 报告封面）
大字号主标题（极轻字重）+ kicker 小标 + 一个主色块或细线装饰 + 底部 meta。比例常用 16:9 或 3:4。背景留白为主，靠排版撑场。

### 2. 流程 / 结构图
把步骤、流程、架构画成节点+连线。简单流程用纯 CSS（下方模板）；复杂架构建议用 **Mermaid**（`<pre class="mermaid">graph LR; A-->B-->C</pre>` + 引 mermaid.js，`securityLevel:"strict"`）。

### 3. 信息图（infographic）
纵向长图，把要点/对比/数据分块排列，每块一个图标式编号 + 标题 + 说明。块之间用细线或留白分隔，不用满色块。

### 4. 数据图表
用 **Chart.js**。配色用下方克制色组。坐标轴弱化（灰色细线）、去掉多余网格、数字用 tnum。一张图一个结论，标题写结论而非"XX统计"。

## 可复制模板

### A. 封面图
```html
<div style="aspect-ratio:16/9;background:#fafaf8;padding:7%;display:flex;flex-direction:column;justify-content:center;font-family:'Inter','PingFang SC',sans-serif;">
  <div style="font-family:'JetBrains Mono',monospace;font-size:13px;letter-spacing:.28em;text-transform:uppercase;color:#737373;margin-bottom:24px;">▸ 报告 · 2026</div>
  <div style="font-weight:200;font-size:clamp(36px,6vw,72px);line-height:1.02;letter-spacing:-.03em;color:#0a0a0a;">主标题做到<b style="font-weight:600;color:#002FA7;">视觉化</b></div>
  <div style="margin-top:24px;font-size:18px;color:#737373;">副标题一句话说清楚。</div>
</div>
```

### B. CSS 流程结构图（节点+箭头）
```html
<div style="display:flex;align-items:center;gap:0;font-family:'PingFang SC',sans-serif;flex-wrap:wrap;">
  <div class="node">输入</div><div class="arr">→</div>
  <div class="node">处理</div><div class="arr">→</div>
  <div class="node accent">输出</div>
</div>
<style>
.node{border:1.5px solid #e2e2de;border-radius:4px;padding:16px 24px;font-weight:600;background:#fff;}
.node.accent{border-color:#002FA7;color:#002FA7;}
.arr{color:#a3a3a3;padding:0 16px;font-size:20px;}
</style>
```

### C. Chart.js 数据图（克制配色）
```html
<canvas id="c" style="max-height:360px"></canvas>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.5.0/dist/chart.umd.js"></script>
<script>
const PALETTE=['#002FA7','#5B7BFF','#9db4f0','#c7d4f5','#e2e2de']; // 同色系低饱和
new Chart(document.getElementById('c'),{type:'bar',
 data:{labels:['银川','吴忠'],datasets:[{data:[8,2],backgroundColor:PALETTE[0],borderRadius:3}]},
 options:{responsive:true,maintainAspectRatio:false,
  plugins:{legend:{display:false},title:{display:true,text:'银川占校区总数八成',font:{size:15,weight:'600'},color:'#0a0a0a'}},
  scales:{x:{grid:{display:false},ticks:{color:'#737373'}},y:{grid:{color:'#f0f0ee'},ticks:{color:'#737373'},border:{display:false}}}}});
</script>
```

## 工作流程

1. 判断要做哪类图（封面/流程/信息图/数据图）。
2. 选对应模板，套用通用设计铁律的 token。
3. 填内容；图表标题写"结论"不写"标题"。
4. 自检：是否克制？颜色是否在一个体系内？留白对齐是否到位？一眼能否看懂？
5. 保存 HTML，给查看链接；要图片则提示截图。
