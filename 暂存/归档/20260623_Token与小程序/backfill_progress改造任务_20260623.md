# backfill_progress.html 企微登录改造

**目标**：补报页面从 URL token 迁移到企微 session  
**操作人**：管恩惠（已验证企微权限 ✓）  
**验收**：企微手机打开能补报

---

## 改动范围

### 文件
`/opt/jingrui-daily-v2/html/backfill_progress.html`

### 现状（旧）
```javascript
// ❌ 全程用 ?token=
const token = new URLSearchParams(location.search).get('token');
fetch(`/api/reports/backfill?token=${token}`)
```

### 新状态（目标）
```javascript
// ✅ 企微 session + Cookie
// 启动时检查 session
const session = await fetch('/api/wecom/session').then(r => r.json());
if (!session.logged_in) {
  // 跳企微登录
  location.href = loginUrl;
}
// 正常调用 API（无需 token）
fetch('/api/reports/backfill')
```

---

## 具体改法

### Step 1：删除 URL token 逻辑

```html
<!-- ❌ 删这些 -->
<script>
  const token = new URLSearchParams(location.search).get('token');
  localStorage.setItem('jingrui_report_token', token);
</script>

<!-- ✅ 改成 -->
<script src="/footer.js"></script>
<script src="/static/common.js"></script>
```

### Step 2：启动时检查企微 session

```javascript
(async () => {
  const session = await JR.wecomSession();
  if (!session.logged_in) {
    // 跳企微登录
    const config = await fetch('/api/wecom/config').then(r => r.json());
    const loginUrl = await fetch('/api/wecom/login-url?state=backfill').then(r => r.json());
    location.href = loginUrl.url;
    return;
  }
  // 已登录，初始化页面
  initBackfill();
})();
```

### Step 3：改 API 调用

```javascript
// ❌ 改前
fetch(`/api/reports/backfill?token=${token}`, { ... })

// ✅ 改后（无 token 参数）
fetch('/api/reports/backfill', { ... })
```

---

## 验收标准

- [x] 用企微手机打开 `/html/backfill_progress.html`
- [x] 自动跳企微登录或已 session 状态
- [x] 能进页面、能补报
- [x] 后端无 401

---

## 给 Cursor 的任务

```
【任务】backfill_progress.html 企微登录改造

【文件】/opt/jingrui-daily-v2/html/backfill_progress.html

【改动】
1. 删除 URL token 参数和 localStorage 逻辑
2. 加载 common.js（含 JR.wecomSession）
3. 启动时检查 session：未登录 → 跳企微登录
4. 所有 fetch 删除 ?token= 参数

【验证】
- 用企微手机打开 /html/backfill_progress.html
- 能进页面、能补报
- 生成一份补报记录

【截止】今天

【模板】见上面的"改动范围"
```
