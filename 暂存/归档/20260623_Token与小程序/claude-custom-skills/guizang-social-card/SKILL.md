---
name: "guizang-social-card"
description: "把长文拆成小红书图文卡片（竖版 3:4）和公众号封面（横版）。需要做小红书笔记配图、公众号封面、朋友圈长图、社交媒体图文卡片时使用。"
---

# Guizang Social Card — 长文变社交卡片

把长文 / 观点拆成**适合社交平台的精美图文卡片**。两类产出：小红书竖版卡片组、公众号封面。标准：在信息流里一眼抓住人，又不廉价。

## 小红书卡片（竖版 3:4，一组多张）

### 规格
- 比例 `aspect-ratio:3/4`（或 1080×1440），一篇内容拆成 **封面卡 1 张 + 内容卡 3-6 张**。
- 手机上看，所以字要大、要点要少、一张卡一个点。

### 设计
- **封面卡**：超大标题（占视觉中心）+ 一句钩子。标题用对比色或高亮色块强调关键词。可加序号"1/6"。
- **内容卡**：顶部小标题 + 中间要点（大字）+ 适当留白。统一视觉模板（同配色、同字体、同版式），成组才专业。
- 配色：选 1 个主色调，全组统一。小红书偏好**暖色/高级灰/莫兰迪色**，不要荧光色。
- 字体：中文 `PingFang SC` 粗细搭配（标题 600-700，正文 400）；关键数字/英文用 `Inter`。
- 留白比正常文档更多（手机小屏，挤了就难看）。

### 模板（小红书内容卡）
```html
<div style="aspect-ratio:3/4;width:360px;background:#faf6f0;padding:48px 40px;display:flex;flex-direction:column;font-family:'PingFang SC',sans-serif;position:relative;">
  <div style="font-family:'Inter',monospace;font-size:13px;letter-spacing:.2em;color:#b5462f;font-weight:600;">02 / 06</div>
  <div style="margin-top:auto;margin-bottom:auto;">
    <div style="font-size:15px;color:#a8650a;font-weight:600;margin-bottom:16px;">▌ 小标题</div>
    <div style="font-size:30px;font-weight:700;line-height:1.35;color:#2a2420;letter-spacing:-.01em;">核心要点用<span style="background:linear-gradient(transparent 60%,#ffe08a 60%);">大字+高亮</span>讲清楚</div>
    <div style="font-size:15px;color:#6b5d52;margin-top:20px;line-height:1.7;">补充一两句说明，不要太长。</div>
  </div>
  <div style="font-family:'Inter';font-size:12px;color:#b3a89c;letter-spacing:.1em;">@账号名</div>
</div>
```

## 公众号封面（横版）

### 规格
- 主封面 `2.35:1`（900×383）+ 朋友圈分享小图 `1:1`，常一起出。
- 标题要在小尺寸下也看得清，所以字大、对比强。

### 设计
- 大标题（极轻或极粗两极字重）+ 品牌色块/细线 + 简洁背景。
- 一个主色 + 中性底。可放期号/栏目名做 mono 小标。
- 不要塞满，留白让标题透气。

### 模板（公众号横版封面）
```html
<div style="aspect-ratio:2.35/1;background:#0a0a0a;color:#fff;padding:6% 7%;display:flex;flex-direction:column;justify-content:center;font-family:'PingFang SC',sans-serif;">
  <div style="font-family:'Inter',monospace;font-size:12px;letter-spacing:.26em;text-transform:uppercase;color:#5B7BFF;margin-bottom:14px;">VOL.12 · 鲸锐</div>
  <div style="font-weight:200;font-size:clamp(28px,4vw,48px);line-height:1.1;letter-spacing:-.02em;">标题关键<b style="font-weight:700;color:#5B7BFF;">信息</b>突出</div>
</div>
```

## 工作流程

1. 判断做小红书卡片组还是公众号封面。
2. 提炼内容：小红书拆成封面+若干内容卡（一卡一点）；公众号提炼一句标题。
3. 定一个统一配色和模板，全组复用（一致性 = 专业感）。
4. 字号放大、留白加足（社交图比文档更需要呼吸感）。
5. 输出 HTML（每张卡一个容器），提示用浏览器截图导出 PNG（按对应比例裁）。

记住：社交卡片成组出现时，**视觉统一**比单张精致更重要。
