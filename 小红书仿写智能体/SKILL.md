---
name: xhs-viral-rewrite
description: 小红书爆款仿写智能体 - 全自动流程 (分析->文案->作图->上传)
workflow: .agent/workflows/auto-create-viral-note.md
---

# 小红书爆款仿写智能体 (全自动版)

## 核心功能
只需一步指令，即可完成从内容仿写到飞书发布的全流程。

### 全自动工作流包含：
1. **智能仿写 (P1)**：深度分析爆款逻辑，创作新文案。
2. **美学设计 (P2)**：基于 `p2.md` 生成高颜值 HTML 卡片。
3. **自动作图 (Puppeteer)**：无需手动截图，后台自动渲染高清 PNG。
4. **自动上传 (Feishu)**：图文自动同步至飞书多维表格。

## 快速开始

请直接发送指令：
> **请执行自动仿写流程，目标文件夹 ID 是 69588**

或使用 Slash Command（如果支持）：
> **/auto-create-viral-note**

## 依赖文件
- `p1.md` / `p2.md`: 核心提示词
- `generated_card.html`: 临时生成的卡片代码
- `screenshot.js`: 图片生成脚本 (Node.js + Puppeteer)
- `../upload_to_feishu.py`: 飞书上传脚本

## 常见问题
- **图片生成失败？** 请确保安装了 Node.js 且运行了 `npm install puppeteer`。
- **上传失败？** 请检查 `python3` 环境及 `upload_to_feishu.py` 路径。
