# Cooper 写作规范（Cooper Writing Standards）

[![Skill Type](https://img.shields.io/badge/Skill-Claude%20Code%20%7C%20OpenAI%20%7C%20Copilot-4B8BBE)](https://github.com/Ha0504/cooper-writing-standards)
[![Python](https://img.shields.io/badge/Python-3.8%2B-blue)](scripts/validate_doc.py)

**创建规范化的 Cooper 文档** — 数据报告、周报、技术方案、会议纪要。自动验证格式、强制执行数据规范。

> 适用平台：Claude Code / ChatGPT / GitHub Copilot Chat / 其他支持 `.agents/skills/` 的 AI 编程代理。

## 快速开始

### 1. 克隆到你的项目

```bash
# 在项目根目录执行
mkdir -p .agents/skills
cd .agents/skills
git clone https://github.com/Ha0504/cooper-writing-standards.git write-docs
```

或者作为子模块：

```bash
git submodule add https://github.com/Ha0504/cooper-writing-standards.git .agents/skills/write-docs
```

### 2. 直接使用

安装后 AI 代理会自动识别。你只需要说：

> "帮我把这个数据写成 Cooper 文档"
> "写一份本周的周报"
> "整理会议纪要，我来补内容"

代理会按模板、按规范自动执行，并在创建后自动运行 `validate_doc.py` 验证。

## 能做什么

| 文档类型 | 触发词 |
|----------|--------|
| 数据报告 | 数据报告、分析报告、取数、看数据 |
| 周报 | 周报、本周总结 |
| 技术方案 | 技术方案、设计方案、架构 |
| 会议纪要 | 会议纪要、会议记录、开会 |

## 强制规范

AI 代理自动执行以下规则：

- ✅ **只有一个 H1**，不跳标题级
- ✅ **结论先行**：每段首句是总结
- ✅ **表格数字 `<br>` 转义**：防止 Cooper 将 `70.81` 误识别为序号
- ✅ **百分比汇总 ≠ 简单平均**：`TOTAL 行覆盖率 = 分子合计 / 分母合计`
- ✅ **量化表达**：禁用"明显提升"→ 改为"提升 15.3%"
- ✅ **文档信息行**：作者、日期、状态必填

## 手动验证

```bash
# 验证文档
python3 scripts/validate_doc.py document.md

# 通过管道
cat report.md | python3 scripts/validate_doc.py --stdin
```

检查项：
1. 标题层级（一个 H1，不跳级）
2. 表格格式（表头行 + 分隔行）
3. 表格数字 `<br>` 转义
4. 百分比汇总正确性
5. 必要区块（文档信息、结论、附录）
6. 关键元素（作者、日期、状态）

## 目录结构

```
write-docs/
├── SKILL.md                  # 核心技能定义（所有代理共读）
├── agents/
│   ├── claude.yaml           # Claude Code 配置
│   └── openai.yaml           # OpenAI/Copilot 配置
├── assets/
│   ├── report-template.md    # 数据报告模板
│   ├── weekly-template.md    # 周报模板
│   ├── meeting-template.md   # 会议纪要模板
│   └── tech-plan-template.md # 技术方案模板
├── references/
│   ├── writing-standards.md  # 完整写作规范
│   └── cooper-mcp-guide.md   # Cooper MCP 操作指南
├── scripts/
│   └── validate_doc.py       # 自动验证脚本
└── README.md
```

## 环境要求

- Python 3.8+
- 支持的 AI 代理（任选其一）：
  - [Claude Code](https://claude.ai/code)
  - [GitHub Copilot Chat](https://github.com/features/copilot)
  - 其他支持 `.agents/skills/` 规范的代理

## 常见问题

**Q: 提示 validate_doc.py 找不到？**
A: 确保在项目根目录执行，路径为 `.agents/skills/write-docs/scripts/validate_doc.py`。

**Q: Cooper MCP 工具不可用？**
A: 非 Claude Code 平台可忽略 MCP 工具调用，代理会提示你手动创建文档。

**Q: 怎么添加新的文档模板？**
A: 在 `assets/` 下新建 `xxx-template.md`，然后在 `SKILL.md` 的文档类型表中添加一行。
