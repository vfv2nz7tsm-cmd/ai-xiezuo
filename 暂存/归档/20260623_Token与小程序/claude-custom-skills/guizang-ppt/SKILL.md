---
name: "guizang-ppt"
description: "把文章/观点/大纲变成单文件 HTML 横向翻页演示文稿——PPT、演讲图、分享图，能拿去集团汇报或大屏演讲。需要做幻灯片、演示、汇报 deck、把内容做成一页页翻的演讲材料时使用。"
---

# Guizang PPT — 观点变演讲 Deck

把用户的内容做成**横向翻页的单文件 HTML 演示文稿**，左右键翻页，每屏一页，能投屏汇报。质量标准：拿到投影仪上不丢人。

## 设计原则（决定专不专业）

- **一页一观点**：每页只讲一件事，标题大、要点少。禁止把一页塞满文字。
- **一个高亮色**：全篇 1 个主色 + 中性灰阶。严肃汇报用克莱因蓝 `#002FA7`，品牌内容用暖色。
- **字号对比狠**：页面主标题极轻字重（200）+ 巨大字号（6-9vw）+ 负字距；正文 400 字重。
- **字体**：中文 `PingFang SC`，西文/数字 `Inter`，页码/标签/kicker 用等宽 `JetBrains Mono` 大写带字距。
- **留白**：页面四周留足 padding（5vh 5vw 起）；内容垂直居中或顶部对齐，不贴边。
- **装饰极简**：极细线、点阵、mono 大写小标题。不要立体阴影、不要花哨过渡。

## 两种风格

**瑞士国际主义（默认，汇报/数据/严肃）**：底 `#fafaf8`、墨 `#0a0a0a`、高亮 IKB 蓝；无衬线；高反差；大字号极轻字重；几乎无圆角。

**电子杂志（品牌/内容/有温度）**：底米白 `#faf6f0`；标题可用衬线 `Source Han Serif`；高亮暖色（赭石 `#a8650a`）；首字下沉、引语斜体大字。

## 页面类型配方

- **封面页**：kicker 小标 + 巨大主标题 + 一句副标 + 底部 meta（日期/出品）。
- **目录页**：mono 编号 + 章节名，纵向列表。
- **内容页**：左侧大标题/编号，右侧要点（每点一行，前面加 mono 序号或细线）。
- **数据页**：把关键数字做成超大字号 hero（`font-weight:800; font-size:18vw; font-feature-settings:"tnum"`）+ 一句解读。
- **对比页**：左右两栏，中间细分隔线。
- **结尾页**：一句话结论/行动号召 + 联系方式。

## Deck 骨架（含翻页 JS，复制后改）

```html
<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Deck</title><style>
:root{color-scheme:light;--paper:#fafaf8;--ink:#0a0a0a;--grey:#737373;--accent:#002FA7;
  --sans:"Inter","Helvetica Neue",Arial,sans-serif;--zh:"PingFang SC","Microsoft YaHei",sans-serif;
  --mono:"JetBrains Mono","SF Mono",monospace;}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:100%;height:100%;overflow:hidden;background:var(--paper);color:var(--ink);
  font-family:var(--sans),var(--zh);-webkit-font-smoothing:antialiased;}
#deck{display:flex;height:100vh;transition:transform .7s cubic-bezier(.77,0,.175,1);}
.slide{flex:0 0 100vw;height:100vh;padding:6vh 6vw;display:flex;flex-direction:column;
  justify-content:center;position:relative;overflow:hidden;}
.slide.dark{background:var(--ink);color:var(--paper);}
.slide.accent{background:var(--accent);color:#fff;}
.kicker{font-family:var(--mono);font-size:12px;letter-spacing:.28em;text-transform:uppercase;
  color:var(--grey);margin-bottom:3vh;display:inline-flex;align-items:center;gap:.8em;}
.kicker::before{content:"";width:30px;height:1px;background:var(--accent);}
.slide.accent .kicker,.slide.dark .kicker{color:rgba(255,255,255,.7);}
h1{font-weight:200;font-size:clamp(40px,8vw,110px);line-height:.98;letter-spacing:-.03em;}
h1 b{font-weight:600;color:var(--accent);}
.slide.accent h1 b,.slide.dark h1 b{color:#fff;}
h2{font-weight:300;font-size:clamp(28px,4vw,54px);letter-spacing:-.02em;}
.lead{font-size:clamp(16px,1.6vw,22px);color:var(--grey);margin-top:3vh;max-width:780px;}
.hero{font-weight:800;font-size:clamp(80px,18vw,260px);line-height:.85;letter-spacing:-.04em;
  font-feature-settings:"tnum";color:var(--accent);}
.pts{margin-top:4vh;list-style:none;}
.pts li{font-size:clamp(16px,1.8vw,24px);padding:14px 0;border-top:1px solid rgba(127,127,127,.25);
  display:flex;gap:1em;}
.pts li .n{font-family:var(--mono);color:var(--accent);font-size:.8em;}
.foot{position:absolute;bottom:4vh;left:6vw;right:6vw;display:flex;justify-content:space-between;
  font-family:var(--mono);font-size:11px;letter-spacing:.12em;text-transform:uppercase;color:var(--grey);}
.pager{position:fixed;bottom:3vh;right:3vw;font-family:var(--mono);font-size:12px;color:var(--grey);z-index:99;}
</style></head><body>
<div id="deck">
  <section class="slide"><div class="kicker">出品 · 2026</div><h1>主标题<br><b>关键词</b></h1><p class="lead">副标题一句话。</p></section>
  <section class="slide"><div class="kicker">数据</div><div class="hero">10<span style="font-size:.3em;color:var(--grey)"> 校区</span></div><p class="lead">解读这个数字。</p></section>
  <!-- 更多 .slide -->
</div>
<div class="pager"><span id="cur">1</span> / <span id="tot">1</span></div>
<script>
let i=0;const deck=document.getElementById('deck');const s=deck.querySelectorAll('.slide');
document.getElementById('tot').textContent=s.length;
function go(n){i=Math.max(0,Math.min(s.length-1,n));deck.style.transform=`translateX(-${i*100}vw)`;
  document.getElementById('cur').textContent=i+1;}
addEventListener('keydown',e=>{if(e.key==='ArrowRight'||e.key===' ')go(i+1);if(e.key==='ArrowLeft')go(i-1);});
addEventListener('click',e=>{if(e.clientX>innerWidth/2)go(i+1);else go(i-1);});
</script></body></html>
```

## 工作流程

1. 把内容拆成页（封面 → 目录 → 若干内容/数据页 → 结尾），一页一观点。
2. 选风格（严肃=瑞士，品牌=杂志）。
3. 套骨架，逐页填，关键数字一定做成 hero 大字。
4. 自检：每页是否只讲一件事？标题够大够轻？只有一个高亮色？留白够吗？
5. 保存 `.html`，给查看链接，提示左右键/点击翻页。
