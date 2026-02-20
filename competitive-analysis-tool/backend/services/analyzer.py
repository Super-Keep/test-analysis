import json
from datetime import datetime


from typing import List


def compare_competitors(competitors_data: List[dict]) -> dict:
    """对比多个竞品，生成结构化分析"""
    names = [c["name"] for c in competitors_data]

    # 功能矩阵
    all_features = set()
    for c in competitors_data:
        for item in c.get("features", []):
            all_features.add(item.get("title", "N/A"))

    feature_matrix = []
    for feature in sorted(all_features):
        row = {"feature": feature}
        for c in competitors_data:
            has = any(feature == item.get("title") for item in c.get("features", []))
            row[c["name"]] = "✅" if has else "❌"
        feature_matrix.append(row)

    return {
        "competitors": names,
        "feature_matrix": feature_matrix,
        "pricing": [{"name": c["name"], "pricing": c.get("pricing", [])} for c in competitors_data],
        "summary": [{"name": c["name"], "description": c.get("description", "")} for c in competitors_data],
    }


def generate_report_markdown(title: str, analysis: dict) -> str:
    """生成 Markdown 格式的分析报告"""
    now = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")
    names = analysis.get("competitors", [])

    lines = [
        f"# {title}",
        f"\n生成时间: {now}\n",
        "## 概述",
        f"本报告对比分析了以下 {len(names)} 个竞品: {', '.join(names)}\n",
        "## 功能对比",
    ]

    # 功能矩阵表格
    matrix = analysis.get("feature_matrix", [])
    if matrix:
        header = "| 功能 | " + " | ".join(names) + " |"
        sep = "|---" * (len(names) + 1) + "|"
        lines.extend([header, sep])
        for row in matrix:
            cells = "| " + row["feature"] + " | " + " | ".join(row.get(n, "❓") for n in names) + " |"
            lines.append(cells)
    else:
        lines.append("暂无功能对比数据。\n")

    lines.append("\n## 定价对比")
    for p in analysis.get("pricing", []):
        lines.append(f"\n### {p['name']}")
        if p["pricing"]:
            for item in p["pricing"]:
                lines.append(f"- {item.get('content', 'N/A')[:200]}")
        else:
            lines.append("暂无公开定价信息。")

    lines.append("\n## 优劣势分析")
    for s in analysis.get("summary", []):
        lines.append(f"\n### {s['name']}")
        lines.append(s.get("description", "暂无描述") or "暂无描述")

    lines.extend([
        "\n## 建议",
        "基于以上分析，建议关注各竞品的差异化功能和定价策略，寻找市场空白点。",
        f"\n---\n*报告由竞争分析工具自动生成 | {now}*",
    ])

    return "\n".join(lines)
