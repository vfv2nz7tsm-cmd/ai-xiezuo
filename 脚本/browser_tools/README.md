# Browser Tools

用于本机网页、HTML 交付物和生产静态页的 Playwright 验证。

## 环境

- Python venv：`/Volumes/Lexar2T/AI协作/脚本/browser_tools/.venv`
- Python Playwright：已安装
- 默认浏览器解析顺序：
  1. Playwright 默认浏览器
  2. 本机已缓存的 Chrome for Testing：`~/Library/Caches/ms-playwright/chromium-1208/...`
  3. 系统 Google Chrome：`/Applications/Google Chrome.app/Contents/MacOS/Google Chrome`

Playwright 1.60.0 自带 Chromium 1223 下载在 2026-06-08 多次长时间卡住，已停止；当前脚本会优先使用本机已完整安装的 `chromium-1208` 缓存。

## 常用命令

```sh
/Volumes/Lexar2T/AI协作/脚本/browser_tools/.venv/bin/python \
  /Volumes/Lexar2T/AI协作/脚本/browser_tools/verify_html.py \
  /path/to/index.html \
  --out /path/to/verification
```

## 说明

- 该脚本会跑桌面和手机两个视口。
- 检查页面标题、背景资源、横向溢出、指定链接。
- 默认截图输出到目标 HTML 同目录的 `verification/`。
