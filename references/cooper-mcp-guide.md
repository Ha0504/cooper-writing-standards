# Cooper MCP 操作指南

## 环境确认

本技能通过 Claude Code 内置的 Cooper MCP 工具直接操作，无需安装额外依赖。

可用工具：
- `mcp__cooper__createCooperDocument` — 创建文档
- `mcp__cooper__readContent` — 读取文档
- `mcp__cooper__getCooperSpaceDirectory` — 浏览目录
- `mcp__cooper__addCooperDocumentCooperators` — 添加协作者
- `mcp__cooper__search` — 搜索内容

## 创建文档

```python
mcp__cooper__createCooperDocument(
    spaceId="{团队空间ID}",     # 个人空间传 "0"
    parentId="{父目录ID}",      # 根目录传 "0"
    name="{文档标题}",
    content="{markdown内容}"
)
```

**注意**: 返回同时包含 `docId` 和 `resourceId`，后续操作必须用 `resourceId`。

## 确定 spaceId 和 parentId

### 方法 1: 查团队空间列表
```python
mcp__cooper__listCooperSpaces(type=1)  # 1=我拥有的, 2=我参与的
```

### 方法 2: 浏览目录
```python
mcp__cooper__getCooperSpaceDirectory(spaceId="{ID}", parentId="0")
```

### 方法 3: 搜索已有文档
```python
mcp__cooper__search(key="关键词", spaceId="0", pageNum=0, pageSize=10)
```

## 添加协作者

```python
mcp__cooper__addCooperDocumentCooperators(
    resourceId="{文档resourceId}",
    invitees="{LDAP1},{LDAP2}",
    permission=1,       # 1=只读, 2=编辑, 32=下载, 可按位相加
    notifyDc=True
)
```

## 命名规范

### 数据报告
`{主题}-{时间范围}-v{版本号}`
示例: `BGC覆盖率-12月_v1`、`GMV趋势-6月-W4_v2`

### 周报
`{姓名}-周报-{MM.DD}`
示例: `吴碧洋-周报-06.30`

### 技术方案
`{项目}-{方案名}-v{版本号}`
示例: `BGC-候选池排序方案-v1`

### 会议纪要
`{主题}-会议纪要-{YYYYMMDD}`
示例: `BGC审查-会议纪要-20260629`

### 通用规则
- 不使用 `/` `\` `:` `*` `?` `"` `<` `>` `|` 等特殊字符
- 不包含正则元字符 `[ ] ( ) { } . * + ? ^ $ \ |`
- 避免过长的名称（建议 ≤ 50 字符）
- 版本号整数递增：v1 → v2 → v3
