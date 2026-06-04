# ImageGen 本地使用说明

生成日期：2026-05-12

## 一、默认方式

优先使用 Codex 内置 `image_gen` 工具。

适合：

- 海报
- 配图
- 产品图
- 人物/场景图
- 透明需求的普通抠图
- 需要快速出图的营销素材

## 二、何时用 CLI 备用方案

只有在你明确要求下面这些情况时，再走 CLI：

- 你要指定 OpenAI 模型路径
- 你要真透明 PNG，且内置 chroma-key 方案不够
- 你要批量生成很多张并要求更细控制
- 你明确说“用 CLI / API 跑”

## 三、当前可用环境

- Python：`3.13.3`
- 独立虚拟环境：`/Users/sardguo/.codex/venvs/openai-imagegen`
- OpenAI SDK：已安装
- 环境文件：`/Users/sardguo/.codex/openai-imagegen.env`
- 自动加载：已写入 `~/.zshrc`

## 四、CLI 运行方式

先进入环境：

```bash
source /Users/sardguo/.codex/openai-imagegen.env
source /Users/sardguo/.codex/venvs/openai-imagegen/bin/activate
```

然后按需要调用你本地的 imagegen 脚本或 OpenAI SDK。

## 五、推荐工作流

1. 先说清楚用途：封面、海报、配图、营销图、透明图。
2. 我先用内置 `image_gen` 生成。
3. 如果要项目落地，我再把最终图放进当前工作目录。
4. 如果你明确要 CLI，我再用本地虚拟环境和 `OPENAI_BASE_URL` / `OPENAI_API_KEY` 跑。

## 六、你这边的约定

后面你只要说：

- “出一张图”
- “做封面”
- “做海报”
- “做透明图”
- “按这个风格再来 3 张”

我会默认先走内置 `image_gen`。

