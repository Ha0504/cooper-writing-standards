---
name: cooper-writing-standards
description: Cooper 文档写作规范与模板。当需要创建/编辑 Cooper 文档、写数据报告、周报、需求文档、技术方案、会议纪要时自动启用。强制执行统一的文档结构、标题层级、表格规范和数据展示标准。也适用于用户说"把这个写到 Cooper 里"、"帮我整理成文档"、"生成一份报告"等场景。
---

# Cooper 文档写作规范

## 核心原则

1. **结论先行** — 每段第一句是总结，数字支撑在后
2. **模板驱动** — 不同文档类型有固定模板，不自由发挥
3. **先验证再发布** — 创建后跑 `validate_doc.py`，通过后才算完成

## 工作流程

```
用户提需求 → 判断文档类型 → 读取对应模板 → 填充内容 → 验证 → 创建到 Cooper
```

## 文档类型与模板

| 类型 | 模板文件 | 触发词 |
|------|----------|--------|
| 数据报告 | `assets/report-template.md` | 数据报告、分析报告、取数、看数据 |
| 周报 | `assets/weekly-template.md` | 周报、本周总结 |
| 技术方案 | `assets/tech-plan-template.md` | 技术方案、设计方案、架构方案 |
| 会议纪要 | `assets/meeting-template.md` | 会议纪要、会议记录、开会 |

**第一步：读取对应模板** — 每次创建文档前，先用 Read 工具读取 `assets/{type}-template.md`，按模板结构填充。

## 标题层级

```
# 一级标题 = 文档标题（整个文档唯一）
## 二级标题 = 大章节
### 三级标题 = 小节
#### 四级标题 = 尽量不用
```

- 一个文档只有一个 H1
- 不跳级，H2 至少两个否则合并

## 强制区块

每个文档必须包含：

1. **文档信息行**（顶部）: `> **作者**: | **日期**: | **状态**:`
2. **结论/摘要区**: 3-5 条核心结论
3. **正文区**: 按模板结构展开
4. **附录区**（底部）: 数据来源、SQL 链接、相关文档

## 创建到 Cooper

```python
mcp__cooper__createCooperDocument(
    spaceId="{空间ID}",          # 个人空间 "0"，团队空间查 listCooperSpaces
    parentId="{父目录ID}",        # 根目录 "0"
    name="{按命名规范}",           # 详见 references/cooper-mcp-guide.md
    content="{markdown内容}"
)
# ⚠️ 返回的 resourceId 用于后续操作（添加协作者等）
```

### 获取 spaceId
1. 团队空间: `mcp__cooper__listCooperSpaces(type=1)` 查我拥有的空间
2. 浏览目录: `mcp__cooper__getCooperSpaceDirectory(spaceId, parentId="0")`

### 添加协作者
```python
mcp__cooper__addCooperDocumentCooperators(
    resourceId="{文档ID}",
    invitees="{LDAP1},{LDAP2}",
    permission=1,           # 1=只读 2=编辑 32=下载
    notifyDc=True
)
```

## 发布前自检

用 `scripts/validate_doc.py` 验证内容：

```bash
python3 .agents/skills/write-docs/scripts/validate_doc.py <文档内容>
```

手动检查清单：
- [ ] 标题层级正确（只有 1 个 H1、无跳级）
- [ ] 表格有表头行、数字格式一致
- [ ] 表格内数字已 `<br>` 转义，防止被误识别为序号
- [ ] 百分比汇总 = 分子合计/分母合计，非简单平均
- [ ] 所有结论有数据支撑
- [ ] 数据源/附录链接可访问
- [ ] 文档状态已标注
- [ ] 已添加协作者（如需）

## 资源索引

### scripts/ — 自动化脚本
- `validate_doc.py` — 验证 markdown 结构合规性。创建文档后必跑。

### references/ — 按需加载的详细规范
- `writing-standards.md` — 完整写作规范（表格格式、数据展示、语言规范、协作流程）
- `cooper-mcp-guide.md` — Cooper MCP 操作详解（spaceId 获取、命名规范、协作者管理）

### assets/ — 文档模板
- `report-template.md` — 数据报告模板
- `weekly-template.md` — 周报模板
- `tech-plan-template.md` — 技术方案模板
- `meeting-template.md` — 会议纪要模板

## 常见错误

| 错误 | 正确做法 |
|------|----------|
| 多个 H1 标题 | 合并为一个文档标题 |
| 标题跳级（H1→H3） | 插入 H2 过渡 |
| 表格无表头 | 第一行必须是 `\| 列名 \| 列名 \|` |
| 表格数字未转义（70.81 → 序号70） | 数字后加 ` <br>`，如 `70.81 <br>` |
| TOTAL行百分比=各明细简单平均 | 应从 SQL 取分子合计/分母合计 |
| 数字无对比基准 | 标注环比/同比/绝对值对比 |
| 模糊表达（"明显提升"） | 改为 "提升 15.3%" |
| 创建文档后不加协作者 | 按 `references/writing-standards.md` 协作规范添加 |
| 文档命名含特殊字符 | 只用中文、英文、数字、连字符、下划线 |
