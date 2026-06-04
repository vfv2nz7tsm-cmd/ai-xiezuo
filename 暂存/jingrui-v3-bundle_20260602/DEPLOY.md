# V3 一体化发布包 · 部署说明

路径：`/Volumes/Lexar2T/AI协作/暂存/jingrui-v3-bundle_20260602/`

## 包内清单

| 路径 | 说明 |
|------|------|
| `routes/attendance.py` | 考勤 API + 表初始化 |
| `routes/wecom_auth.py` | 企微 OAuth 草稿（callback 待接 qyapi） |
| `routes/__init___patch.txt` | 合并到生产 routes/__init__.py |
| `html/attendance.html` | 考勤页 |
| `html/static/common.js` | 公共 fetch/esc |
| `html/summary.html` | 总控台 + 物资/考勤 Tab |
| `html/entry.html` | 入口 + 更多功能 |
| `nginx/jrsport.cn.conf` | HTTPS 域名反代草稿 |
| `secure-template/wecom.json.example` | 企微配置模板 |

## 上线窗口（需老板批准）

```sh
# 1. 备份
ssh root@81.70.174.77 'cd /opt/jingrui-daily-v2 && cp app.py app.py.bak.v3_$(date +%Y%m%d_%H%M%S) && tar czf /root/backup_pre_v3_$(date +%Y%m%d).tgz html routes data/reports.sqlite3'

# 2. 上传 routes + html
scp routes/attendance.py routes/wecom_auth.py root@81.70.174.77:/opt/jingrui-daily-v2/routes/
scp html/attendance.html html/static/common.js html/summary.html html/entry.html root@81.70.174.77:/opt/jingrui-daily-v2/html/
# static 目录需 mkdir -p html/static

# 3. 合并 __init__.py 追加 import
# 4. app.py PUBLIC_STATIC_PATHS 追加 /attendance.html /static/common.js
# 5. secure/wecom.json 从模板填写（600）
# 6. 备案通过后应用 nginx + certbot，轮换 access_token
# 7. systemctl restart daily-report && bash tools/smoke_test.sh
```

## 本地预览

暂存 HTML 需接生产 API 时，可用 `暂存/jingrui-v3/proxy.js` 或浏览器插件；完整联调建议上线窗口在服务器测。

## 回滚

- 恢复 html/*.bak 与删除 routes 中 attendance/wecom_auth import
- 考勤表可保留（不影响旧功能）
