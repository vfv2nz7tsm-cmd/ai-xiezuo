# Browser Tools

用于本机网页、HTML 交付物和生产静态页的 Playwright 验证。

## 环境

- 真源路径：`~/Desktop/AI工作台/脚本/browser_tools/`
- 推荐 Python venv：`~/Desktop/AI工作台/脚本/browser_tools/.venv`
- Python Playwright：如未安装，先在该 venv 内执行 `pip install -r requirements.txt && python -m playwright install chromium`
- 默认浏览器解析顺序：
  1. Playwright 默认浏览器
  2. 本机已缓存的 Chrome for Testing：`~/Library/Caches/ms-playwright/chromium-1208/...`
  3. 系统 Google Chrome：`/Applications/Google Chrome.app/Contents/MacOS/Google Chrome`

Playwright 1.60.0 自带 Chromium 1223 下载在 2026-06-08 多次长时间卡住，已停止；当前脚本会优先使用本机已完整安装的 `chromium-1208` 缓存。

## 常用命令

```sh
~/Desktop/AI工作台/脚本/browser_tools/.venv/bin/python \
  ~/Desktop/AI工作台/脚本/browser_tools/verify_html.py \
  /path/to/index.html \
  --out /path/to/verification
```

## 说明

- 该脚本会跑桌面和手机两个视口。
- 检查页面标题、背景资源、横向溢出、指定链接。
- 默认截图输出到目标 HTML 同目录的 `verification/`。

## 常见踩坑

- `verify_html.py` 默认给本地 HTML 追加测试 `token` query，只用于旧本地链接检查；生产鉴权口径以 `jr_session` Cookie/企微 session 为准，不要把 `?token=` 当成线上入口。
- Lexar2T 路径只作历史备份；新验证脚本和 README 维护都以桌面 `~/Desktop/AI工作台/脚本/browser_tools/` 为准。
- 若 Playwright 浏览器下载卡住，可显式传 `--chrome "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"` 使用系统 Chrome。
- Linux/云端环境没有 macOS Chrome 路径时，需先确认可用浏览器路径；不确定处标「待核实」。
