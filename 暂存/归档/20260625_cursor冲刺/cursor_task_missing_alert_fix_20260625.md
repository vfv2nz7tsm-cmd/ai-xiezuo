# Cursor 执行任务：缺报卡片改为 22:00 后才显示

## 背景

`summary.html` 和 `summary_report.html` 的缺报提醒卡片白天一直显示 42/42，
但提报时间本来就在晚上，白天显示完全是噪音。

## 改动：两个文件，各改一处

### 找到 loadMissingReports 函数

两个文件（`summary.html` 和 `summary_report.html`）里都有类似这样的函数：

```javascript
async function loadMissingReports(date) {
  try {
    const res = await fetch(`/api/report-status/missing?date=${date}`, ...);
    ...
```

### 在函数体最开头加时间判断

```javascript
async function loadMissingReports(date) {
  // 22:00 前不显示缺报卡片（提报截止时间是 22:00）
  const hour = new Date().getHours();
  if (hour < 22) {
    document.getElementById('missingAlert')?.classList.remove('show');
    return;
  }
  // 以下保持不变...
```

## 验证

```bash
# 服务不需要重启（纯前端改动）
# 浏览器刷新 https://jrsport.cn/summary.html
# 现在是白天，缺报卡片应该消失
```

## work_log

追加到 `/Users/sardguo/Desktop/AI工作台/记忆备份/claude-memory-2026-05-23/work_log.md`：

```
## 2026-06-25 修复缺报卡片显示时机
- summary.html / summary_report.html：loadMissingReports 加 22:00 前返回的判断
- 白天不显示缺报卡片，22:00 后才出现
- 纯前端改动，无需重启服务
```
