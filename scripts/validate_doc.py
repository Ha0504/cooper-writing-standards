#!/usr/bin/env python3
"""验证 Cooper 文档是否符合 write-docs 规范。

检查项:
1. 标题层级：只有一个 H1，不跳级
2. 表格格式：有表头行和分隔行
3. 表格数字转义：数字需用 <br> 转义，防止被识别为序号
4. 数值计算：百分比汇总应分子合计/分母合计，非简单平均
5. 必要区块：文档信息区、摘要、正文、附录
6. 关键元素：作者、日期、状态标注
"""

import re
import sys
from pathlib import Path
from typing import Optional


def _extract_number(cell: str) -> Optional[float]:
    """从单元格提取数值，处理 <br> 和 markdown 格式"""
    cleaned = re.sub(r'<br\s*/?>', '', cell)
    cleaned = re.sub(r'\*+', '', cleaned)
    cleaned = cleaned.strip()
    # 匹配数值（含负号、小数点、千分位逗号）
    match = re.search(r'-?[\d,]+\.?\d*', cleaned)
    if match:
        return float(match.group().replace(',', ''))
    return None


def _is_pct_column(header: str) -> bool:
    """判断列是否百分比列"""
    return bool(re.search(r'率|比|%|percent|pct|占比|份额', header, re.IGNORECASE))


def _is_agg_row(cell: str) -> bool:
    """判断是否汇总行"""
    cleaned = re.sub(r'<br\s*/?>', '', cell)
    cleaned = re.sub(r'\*+', '', cleaned)
    cleaned = cleaned.strip()
    return bool(re.search(
        r'^(合计|总计|TOTAL|平均|汇总|ALL|SUM)$', cleaned, re.IGNORECASE
    ))


def _check_aggregation(lines: list[str]) -> list[str]:
    """检查表格中百分比列 TOTAL/合计行是否做了错误简单平均"""
    issues = []
    tables = _parse_tables(lines)

    for table_info in tables:
        headers = table_info["headers"]
        data_rows = table_info["data_rows"]  # (line_no, cells)
        agg_row = table_info["agg_row"]       # (line_no, cells) or None

        if agg_row is None:
            continue

        agg_line_no, agg_cells = agg_row
        header_map = {j: h for j, h in enumerate(headers)}

        for j, agg_cell in enumerate(agg_cells):
            agg_val = _extract_number(agg_cell)
            if agg_val is None:
                continue

            header = header_map.get(j, "")
            if not _is_pct_column(header):
                continue

            # 收集明细行该列的数值
            detail_vals = []
            for _, cells in data_rows:
                if j < len(cells):
                    v = _extract_number(cells[j])
                    if v is not None:
                        detail_vals.append(v)

            if len(detail_vals) < 2:
                continue

            avg = sum(detail_vals) / len(detail_vals)
            # 容忍 ±0.02 的浮点误差
            if abs(agg_val - avg) < 0.02:
                issues.append(
                    f"[计算] 第 {agg_line_no} 行 TOTAL 行「{header.strip()}」={agg_val}，"
                    f"恰好等于上述 {len(detail_vals)} 行百分比的平均值 ({avg:.2f})，"
                    f"疑为简单平均错误。正确做法：分子合计/分母合计"
                )

    return issues


def _parse_tables(lines: list[str]) -> list[dict]:
    """解析文档中所有表格，返回结构化数据"""
    tables = []
    in_table = False
    after_separator = False
    headers = []
    data_rows = []
    agg_row = None
    table_start = 0

    for i, line in enumerate(lines, 1):
        stripped = line.strip()
        if stripped.startswith("|") and stripped.endswith("|"):
            if not in_table:
                in_table = True
                after_separator = False
                headers = []
                data_rows = []
                agg_row = None
                table_start = i
            # 分隔行
            if re.match(r'^\|[\s\-:| ]+\|$', stripped):
                after_separator = True
                continue
            cells_raw = stripped.split("|")[1:-1]
            if not after_separator:
                # 表头行
                headers = [c.strip() for c in cells_raw]
            else:
                # 数据行
                cells_clean = [c.strip() for c in cells_raw]
                # 判断是否汇总行
                if any(_is_agg_row(c) for c in cells_clean):
                    agg_row = (i, cells_clean)
                else:
                    data_rows.append((i, cells_clean))
        elif in_table:
            in_table = False
            if headers and (data_rows or agg_row):
                tables.append({
                    "start": table_start,
                    "headers": headers,
                    "data_rows": data_rows,
                    "agg_row": agg_row,
                })
            headers, data_rows, agg_row = [], [], None

    # 处理文末表格
    if in_table and headers and (data_rows or agg_row):
        tables.append({
            "start": table_start,
            "headers": headers,
            "data_rows": data_rows,
            "agg_row": agg_row,
        })

    return tables


def validate_markdown(content: str) -> list[str]:
    """验证 markdown 内容，返回问题列表"""
    issues = []
    lines = content.split("\n")

    # 1. 标题层级检查
    h1_count = sum(1 for line in lines if line.startswith("# ") and not line.startswith("## "))
    if h1_count == 0:
        issues.append("[标题] 缺少一级标题（文档标题）")
    elif h1_count > 1:
        issues.append(f"[标题] 有 {h1_count} 个一级标题，应该只有 1 个")

    # 2. 检查标题跳级
    prev_level = 0
    for i, line in enumerate(lines, 1):
        if line.startswith("#"):
            level = len(line) - len(line.lstrip("#"))
            if level > prev_level + 1 and prev_level > 0:
                issues.append(f"[标题] 第 {i} 行标题跳级：{prev_level} 级直接到 {level} 级")
            prev_level = level

    # 3. 表格格式检查 + 数字转义检查
    in_table = False
    after_separator = False  # 分隔行之后的行才是数据行
    for i, line in enumerate(lines, 1):
        stripped = line.strip()
        if stripped.startswith("|") and stripped.endswith("|"):
            if not in_table:
                in_table = True
                after_separator = False
            # 检查分隔行
            if re.match(r'^\|[\s\-:| ]+\|$', stripped):
                if not in_table:
                    issues.append(f"[表格] 第 {i} 行：分隔行前必须有表头行")
                after_separator = True
                continue
            # 数据行：检查数字是否需要 <br> 转义
            if after_separator:
                cells = stripped.split("|")[1:-1]  # 去掉首尾空元素
                for j, cell in enumerate(cells):
                    cell_stripped = cell.strip()
                    # 检查单元格是否以数字开头且包含小数点，且未以 <br> 结尾
                    # 如 | 70.81 | 会被 Cooper 解析为序号 "70." + 文本 "81"
                    if (re.search(r'\d+\.\d+', cell_stripped)
                            and not cell_stripped.endswith('<br>')):
                        issues.append(
                            f"[表格] 第 {i} 行第 {j+1} 列："
                            f"数字 '{cell_stripped}' 需要 <br> 转义，"
                            f"否则 Cooper 会将其识别为序号。"
                            f"正确格式: '{cell_stripped} <br>'"
                        )
        elif in_table:
            in_table = False
            after_separator = False

    # 4. 百分比汇总检查：TOTAL/合计行的百分比应 = 分子合计/分母合计，非简单平均
    issues.extend(_check_aggregation(lines))

    # 5. 必要区块检查
    blocks_found = {
        "文档信息": False,
        "结论/摘要": False,
        "附录": False,
    }

    for line in lines:
        if re.search(r'作者.*日期|日期.*作者', line):
            blocks_found["文档信息"] = True
        if re.search(r'核心结论|摘要|会议结论', line):
            blocks_found["结论/摘要"] = True
        if re.search(r'附录|数据源', line):
            blocks_found["附录"] = True

    for block, found in blocks_found.items():
        if not found:
            issues.append(f"[结构] 缺少「{block}」区块")

    # 6. 关键元素检查
    if not re.search(r'\*\*作者\*\*|\*\*日期\*\*|作者.*\|.*日期', content):
        issues.append("[信息] 缺少作者/日期信息行")
    if not re.search(r'草稿|评审中|已发布|已通过', content):
        issues.append("[信息] 缺少文档状态标注（草稿/评审中/已发布）")

    return issues


def main():
    if len(sys.argv) < 2:
        print("用法: python validate_doc.py <markdown文件或内容>")
        print("      或通过管道: echo '...' | python validate_doc.py --stdin")
        sys.exit(1)

    if sys.argv[1] == "--stdin":
        content = sys.stdin.read()
    else:
        filepath = Path(sys.argv[1])
        if not filepath.exists():
            print(f"[错误] 文件不存在: {filepath}")
            sys.exit(1)
        content = filepath.read_text(encoding="utf-8")

    issues = validate_markdown(content)

    if issues:
        print(f"❌ 发现 {len(issues)} 个问题:\n")
        for issue in issues:
            print(f"  {issue}")
        sys.exit(1)
    else:
        print("✅ 文档格式检查通过！")
        sys.exit(0)


if __name__ == "__main__":
    main()
