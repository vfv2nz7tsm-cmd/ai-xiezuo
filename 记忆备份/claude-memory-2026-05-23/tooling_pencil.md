---
name: tooling-pencil
description: pencil MCP 由 Claude 全权调用；用户不在 VS Code 里手动操作设计稿
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 3980e3af-8bf4-42eb-a328-32b667a56cb5
---

设计稿（.pen 文件）走 pencil MCP，由我直接调用完成读/写/导出。用户不会在 VS Code 里手动操作 pencil。

**Why:** 用户明确说过"vs 里面我也不会操作，主要是让你来协调去做"，他只出需求和给反馈。

**How to apply:**
- 收到设计相关需求时直接用 pencil 工具链推进，不要让用户自己点
- 需求不明确时先问三件事：用途/平台尺寸、风格参考、是新建还是改已有 .pen（要路径）
- 产出后用 export_nodes 导图给用户看，而不是让他自己打开 .pen
- 关联：[[collaboration-style]]（直接执行风格一致）
