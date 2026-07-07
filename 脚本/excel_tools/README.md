# excel_tools · Excel 与 OB 采集

依赖：`openpyxl`（`pip3 install openpyxl --user`）。

---

## inspect_excel.py

| 项 | 说明 |
|----|------|
| 用途 | 快速查看 workbook 各 sheet 名与前几行 |
| 输入 | xlsx 路径（参数） |
| 输出 | 终端打印 |
| 运行 | `python3 脚本/excel_tools/inspect_excel.py 文件.xlsx` |
| 风险 | **只读** |

## create_ob_collection_forms.py

| 项 | 说明 |
|----|------|
| 用途 | 生成 Obsidian 资料采集用 Excel 模板（8 类资料） |
| 输入 | 脚本内配置表 |
| 输出 | `~/Desktop/鲸锐工作台/` 或脚本内 `OUT_DIR` xlsx |
| 运行 | `python3 脚本/excel_tools/create_ob_collection_forms.py` |
| 风险 | **写本地 xlsx**；不含学员明细 |

## import_campus_profiles_to_ob.py

| 项 | 说明 |
|----|------|
| 用途 | 从校区经营档案 Excel 生成/更新 Obsidian 摘要笔记 |
| 输入 | 校区档案 xlsx（脚本内或参数） |
| 输出 | `Obsidian知识库/鲸锐体育/校区经营档案/` 下 md |
| 运行 | `python3 脚本/excel_tools/import_campus_profiles_to_ob.py` |
| 风险 | **写 Obsidian**；脱敏后同步；勿写入薪资/手机号 |

---

## 风险边界

- 薪酬/花名册类 xlsx 只做规则摘要，不复制个人工资进 OB
- 大文件路径默认指向鲸锐工作台或 Downloads，改脚本常量前确认文件版本
