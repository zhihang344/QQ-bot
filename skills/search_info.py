"""搜索互联网信息"""
from duckduckgo_search import DDGS


def search_info(query: str) -> str:
    """使用 DuckDuckGo 搜索信息并返回结果摘要"""
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=5))
        if not results:
            return f"未找到与「{query}」相关的信息"

        lines = [f"搜索「{query}」的结果："]
        for i, r in enumerate(results, 1):
            title = r.get("title", "无标题")
            body = r.get("body", "")[:200]
            href = r.get("href", "")
            lines.append(f"\n{i}. {title}\n   {body}\n   链接: {href}")
        return "\n".join(lines)
    except Exception as e:
        return f"搜索失败: {e}。请稍后重试或尝试其他关键词。"
