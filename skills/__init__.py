"""导出工具注册表 build_registry() — 注册所有 7 个任务工具"""
from skills.registry import ToolRegistry, Tool

from skills.search_info import search_info
from skills.check_weather import check_weather
from skills.execute_code import execute_code
from skills.summarize_pdf import summarize_pdf
from skills.download_repo import download_repo
from skills.plan_route import plan_route
from skills.debate import debate


def build_registry() -> ToolRegistry:
    reg = ToolRegistry()

    reg.register(Tool(
        name="search_info",
        description="搜索互联网信息，用于查找实时资料、新闻、百科知识。当用户问'搜索'、'查一下'、'帮我找'等问题时使用。",
        parameters={"query": {"type": "string", "description": "搜索关键词"}},
        func=search_info,
    ))

    reg.register(Tool(
        name="check_weather",
        description="查询天气。支持实时天气和未来天气预报。当用户问'天气'、'温度'、'会不会下雨'、'明天天气'等问题时使用。",
        parameters={
            "city": {"type": "string", "description": "城市名称，如：深圳、北京、上海"},
            "date_str": {"type": "string", "description": "日期，如：明天、后天、2025-05-21。不填则为当前天气"},
        },
        func=check_weather,
    ))

    reg.register(Tool(
        name="execute_code",
        description="在沙箱中执行用户提供的 Python 代码并返回输出。当用户说'帮我写个代码'、'运行这段代码'、'帮我实现一个XX功能'时使用。",
        parameters={
            "code": {"type": "string", "description": "要执行的 Python 代码"},
            "language": {"type": "string", "description": "编程语言，默认 python"},
        },
        func=execute_code,
    ))

    reg.register(Tool(
        name="summarize_pdf",
        description="解析用户发送的 PDF 文件并提取文本内容。当用户发送 PDF 并说'帮我总结'、'这个PDF说了什么'时使用。",
        parameters={
            "file_url": {"type": "string", "description": "PDF 文件的下载链接（QQ Bot 收到文件时会获得下载URL）"},
            "file_path": {"type": "string", "description": "本地 PDF 文件路径（二选一）"},
        },
        func=summarize_pdf,
    ))

    reg.register(Tool(
        name="download_repo",
        description="下载 GitHub 仓库到本地，返回文件结构和 README 内容。当用户说'下载XX仓库'、'帮我看看XX项目代码'时使用。",
        parameters={"repo_url": {"type": "string", "description": "GitHub 仓库完整 URL，如 https://github.com/user/repo"}},
        func=download_repo,
    ))

    reg.register(Tool(
        name="plan_route",
        description="规划从起点到终点的公交/地铁出行路线。默认起点为深圳南方科技大学(SUSTech)。当用户问'怎么去'、'路线'、'交通方式'时使用。",
        parameters={
            "origin": {"type": "string", "description": "起点，默认南方科技大学"},
            "destination": {"type": "string", "description": "目的地，如：故宫、深圳湾公园"},
        },
        func=plan_route,
    ))

    reg.register(Tool(
        name="debate",
        description="进入辩论模式。当用户说'跟我辩论'、'我们辩论一下'、'我要反驳你'时使用。此工具会切换到辩论模式的 System Prompt。",
        parameters={"topic": {"type": "string", "description": "辩论主题（可选）"}},
        func=debate,
    ))

    return reg
