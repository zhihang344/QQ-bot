"""QQ Bot 入口 — 启动 Agent 并连接 QQ"""
import logging
import sys

from config import QQConfig
from qq_client import QQBotGateway
from agent import Agent, SessionManager
from skills import build_registry

# 日志格式
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger("main")


def main():
    app_id = QQConfig.APP_ID
    app_secret = QQConfig.APP_SECRET

    if not app_id or not app_secret:
        log.error("缺少 QQ Bot 配置！")
        log.error("请复制 .env.example 为 .env 并填入你的 AppID 和 AppSecret")
        sys.exit(1)

    # 1. 初始化工具注册表
    log.info("[Init] 注册工具...")
    tools = build_registry()
    log.info(f"[Init] 已注册 {len(tools._tools)} 个工具: {list(tools._tools.keys())}")

    # 2. 初始化会话管理
    sessions = SessionManager(ttl=3600)

    # 3. 初始化 Agent
    log.info("[Init] 初始化 Agent...")
    agent = Agent(sessions=sessions, tools=tools)

    # 4. 创建 QQ Bot 网关
    log.info("[Init] 创建 QQ Bot 网关...")
    gateway = QQBotGateway(app_id=app_id, app_secret=app_secret)
    gateway.set_agent(agent, sessions)

    # 5. 启动
    log.info("[Init] 一切就绪，启动 QQ Bot...")
    try:
        gateway.run()
    except KeyboardInterrupt:
        log.info("[Main] 收到退出信号，关闭 Bot")
    except Exception as e:
        log.error(f"[Main] Bot 异常退出: {e}")
        raise


if __name__ == "__main__":
    main()
