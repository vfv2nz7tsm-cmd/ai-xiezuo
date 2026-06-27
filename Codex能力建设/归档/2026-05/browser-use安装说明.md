# Browser Use 安装说明

生成日期：2026-05-12

## 当前状态

已安装到独立虚拟环境：

`/Users/sardguo/.codex/venvs/browser-use`

已验证：

- `browser-use` 可 import
- `Agent` / `BrowserSession` 可 import
- `playwright` Python 包已安装
- Chromium headless 启动测试通过
- 已能读取 `OPENAI_BASE_URL` / `OPENAI_API_KEY`

## 启动环境

```bash
source /Users/sardguo/.codex/openai-imagegen.env
source /Users/sardguo/.codex/venvs/browser-use/bin/activate
```

## 测试命令

```bash
/Users/sardguo/.codex/venvs/browser-use/bin/python - <<'PY'
from browser_use import Agent, BrowserSession
print("browser-use ready")
PY
```

## 用途

后续可用于：

- 自动打开网页
- 搜索和读取页面
- 登录后操作后台
- 表单填写
- 网页截图
- 网页资料采集
- 后台系统巡检

高风险操作如发布、群发、付款、删除，需要先确认。

