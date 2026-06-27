# Claude Custom Skills · 上传说明

这是 10 个为「鲸锐体育内容创作」打包的 Claude custom skills，可在 **Claude 桌面端 / 网页端 / Cowork** 使用。

## 怎么安装（每个 ZIP 走一遍）

1. 打开 Claude 设置：**Settings（设置）→ Customize（自定义）→ Skills（技能）**
2. 确保已开启 **Code Execution（代码执行）**——custom skill 依赖它运行
3. 点 **Upload skill / 上传**，选择下面任意一个 `.zip` 上传
4. 上传后该 skill 会出现在技能列表，Claude 在合适场景会自动调用，你也可以 `/技能名` 显式触发

> 适用套餐：Free / Pro / Max / Team / Enterprise（需开启 code execution）。自定义 skill 必须打包成 ZIP 上传——这正是这些文件。

## 10 个 Skill 清单

| ZIP | 技能 | 干什么 | 解决你的什么问题 |
|---|---|---|---|
| `html-anything.zip` | html-anything | 任意内容变精美 HTML（海报/卡片/报告） | **排版丑**的通用底座 |
| `guizang-ppt.zip` | guizang-ppt | 观点变 PPT/演讲图/翻页 deck | 集团汇报材料 |
| `baoyu-toolkit.zip` | baoyu-toolkit | 封面/流程图/信息图/数据图工具箱 | **做得丑**的对症药，优先装 |
| `guizang-social-card.zip` | guizang-social-card | 长文拆小红书卡片+公众号封面 | 社交媒体传播物料 |
| `humanizer-zh.zip` | humanizer-zh | 中文去 AI 味 | 文案像真人写 |
| `dbskill.zip` | dbskill | 选题诊断+爆款标题+商业表达 | 内容传播力转化力 |
| `content-research-writer.zip` | content-research-writer | 资料搜索→提纲→引用→初稿全流程 | 有据可查的写作 |
| `khazix-longform.zip` | khazix-longform | 公众号长文/万字报告/热点深度分析 | 深度长文 |
| `notebook-grounded.zip` | notebook-grounded | 基于资料库写作，不胡编 | 严格按材料、不编造 |
| `handdrawn-illustrations.zip` | handdrawn-illustrations | 文章观点画成手绘风配图 | 正文插图（提示词） |

## 几点说明（实话实说）

- 这 10 个是我**按你那张图里 skill 的功能从零写的等效版**，不是你本机 `~/.codex/skills/` 里那些原版的复制。逻辑和能力对标，细节实现可能不同。
- 其中 **notebook-grounded**（对标 NotebookLM）和 **handdrawn-illustrations**（对标小黑插图）是「等效逻辑」：前者是"基于你给的资料严格写作"的方法，非 Google NotebookLM 产品；后者是"手绘涂鸦风格"通用画法，非某位画师的专属画风。
- 装上后如果某个 skill 的效果你不满意，告诉我哪个、差在哪，我改 SKILL.md 重新打包——这套东西可以迭代。

## 建议优先级

先装这 4 个解决你最在意的"丑"：**baoyu-toolkit、html-anything、guizang-ppt、guizang-social-card**。验证好用了，再装其余 6 个文字类的。
