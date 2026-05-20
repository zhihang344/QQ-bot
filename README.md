# QQ Agent Bot — 基于 Python 自研框架

一个运行在 QQ 上的 LLM Agent，支持自然语言对话和 7 种任务工具，基于 `qq-botpy` + `DeepSeek API` 构建。

## 整体架构

```
┌──────────────────────────────────────────────────┐
│                  QQ 用户 (手机 / PC)                │
└──────────────────────┬───────────────────────────┘
                       │ C2C 私聊 / 群 @ 消息
                       ▼
┌──────────────────────────────────────────────────┐
│         QQ Bot 开放平台 (bot.q.qq.com)             │
│         WebSocket Gateway 转发消息                  │
└──────────────────────┬───────────────────────────┘
                       │ OpCode: Identify → Heartbeat
                       ▼
┌──────────────────────────────────────────────────┐
│              qq_client/gateway.py                  │
│  QQBotGateway (继承 botpy.Client)                  │
│  - WebSocket 连接 & 鉴权 (AppID/AppSecret)         │
│  - Intents 事件订阅 (direct_message / guild / ...) │
│  - on_c2c_message_create()  处理私聊               │
│  - on_group_at_message_create() 处理群 @           │
│  - 附件自动下载 (PDF 等) → 本地临时文件              │
│  - 长文本自动分段发送                               │
└──────────────────────┬───────────────────────────┘
                       │ 调用 Agent
                       ▼
┌──────────────────────────────────────────────────┐
│                agent/core.py                       │
│  Agent — LLM + Function Calling 编排               │
│  - System Prompt 定义 Agent 人格                    │
│  - OpenAI 兼容 API → DeepSeek v4-pro               │
│  - Tool Choice: auto → 自动判断何时调用工具          │
│  - 二次调用 LLM 整合 tool results → 生成最终回复     │
└───────────┬──────────────────┬───────────────────┘
            │                  │
            ▼                  ▼
┌──────────────────┐  ┌──────────────────────────────┐
│ agent/session.py  │  │      skills/ (7 tools)        │
│ - 按 OpenID 隔离  │  │  ┌─────────────────────────┐ │
│ - TTL 1h 自动清理 │  │  │ search_info  搜索       │ │
│ - 保留最近 20 轮  │  │  │ check_weather 天气      │ │
│                    │  │  │ execute_code 代码执行   │ │
└──────────────────┘  │  │ summarize_pdf PDF 摘要  │ │
                      │  │ download_repo 仓库下载  │ │
                      │  │ plan_route   路线规划   │ │
                      │  │ debate       辩论模式   │ │
                      │  └─────────────────────────┘ │
                      │  registry.py: ToolRegistry    │
                      └──────────────────────────────┘
```

## 技术栈

| 层级 | 技术 |
|------|------|
| QQ 接入 | `qq-botpy` 腾讯官方 Python SDK, WebSocket mode |
| LLM | DeepSeek v4-pro (OpenAI 兼容 API) |
| 搜索 | DuckDuckGo Search (ddgs) |
| 天气 | 和风天气 API (需 API Key + API Host) |
| 路线规划 | 高德地图 API (需 API Key) |
| PDF 处理 | pypdf (PDF 读取) + fpdf2 / reportlab (PDF 生成) |
| 语言 | Python 3.12 (conda env: `qq_bot`) |

## 项目结构

```
qq_bot/
├── main.py                    # 入口：组装各模块并启动 Bot
├── config.py                  # 配置管理 (从 .env 读取)
├── .env.example               # 配置模板
├── .env                       # 实际凭证 (不提交 git)
│
├── qq_client/                 # QQ 接入层
│   ├── __init__.py
│   └── gateway.py             # QQBotGateway: WS 连接 + 消息收发
│
├── agent/                     # Agent 核心
│   ├── __init__.py
│   ├── core.py                # LLM + Function Calling (ReAct)
│   └── session.py             # 多轮对话会话管理
│
├── skills/                    # 7 个任务工具
│   ├── __init__.py            # build_registry() 注册所有工具
│   ├── registry.py            # ToolRegistry + Tool 类
│   ├── search_info.py         # 1. 搜索信息
│   ├── check_weather.py       # 2. 查天气
│   ├── execute_code.py        # 3. 执行代码
│   ├── summarize_pdf.py       # 4. PDF 摘要
│   ├── download_repo.py       # 5. 下载仓库
│   ├── plan_route.py          # 6. 路线规划
│   └── debate.py              # 7. 辩论模式
│
├── scripts/
│   └── start.sh               # 一键启动脚本
└── evidence/                  # 作业证据 (截图 & 日志)
```

## 功能列表

| # | 工具 | 触发示例 | 依赖 |
|---|------|----------|------|
| 1 | 搜索信息 | "帮我搜索量子计算最新进展" | ddgs (DuckDuckGo) |
| 2 | 查天气 | "深圳今天天气怎么样" | 和风天气 API Key + Host |
| 3 | 执行代码 | "帮我写个快速排序并运行" | Python subprocess + fpdf2, reportlab, pypdf |
| 4 | PDF 摘要 | 在 QQ 发送 PDF 文件 | pypdf |
| 5 | 下载仓库 | "下载 https://github.com/tiangolo/fastapi" | git |
| 6 | 路线规划 | "从SUSTech怎么去故宫" | 高德 API Key |
| 7 | 辩论 | "跟我辩论 AI 会取代人类吗" | 无 (Prompt 模板) |

## 安装与启动

### 1. 环境准备

```bash
# 使用 conda 环境 (Python 3.12)
conda create -n qq_bot python=3.12 -y
/home/jackpot/miniconda3/envs/qq_bot/bin/pip install \
    qq-botpy openai httpx python-dotenv pypdf ddgs fpdf2 reportlab pyyaml \
    -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 2. 配置

```bash
# 编辑 .env 填入:
#   QQ_BOT_APP_ID       - 从 bot.q.qq.com 获取
#   QQ_BOT_APP_SECRET   - 从 bot.q.qq.com 获取
#   LLM_API_KEY         - DeepSeek API Key
#   WEATHER_API_KEY     - 和风天气 API Key (可选)
#   WEATHER_API_HOST    - 和风天气 API Host (可选)
#   AMAP_API_KEY        - 高德地图 API Key (可选)
```

### 3. 启动

```bash
bash scripts/start.sh
```

启动成功标志：

```
[botpy] 登录机器人账号中...
[botpy] 机器人「你的机器人名称」启动成功！
[botpy] 心跳维持启动...
```

### 4. 测试

在 QQ 中搜索你的机器人名称，发送消息即可对话。

### 停止

```
Ctrl + C
```

## 数据流

```
QQ 用户发送消息
  → QQ WebSocket → QQBotGateway.on_c2c_message_create()
    → Agent.chat(user_openid, content)
      → SessionManager.get() 加载历史
      → LLM API (带 tool definitions)
      → 若 model 返回 tool_calls:
          → ToolRegistry.execute() 调用对应 Skill
          → LLM 二次调用整合结果
      → 返回自然语言回复
    → gateway._send_c2c()
  → QQ 用户收到回复
```

## 实现方案说明

本方案采用**自研 Python 框架**（非 OpenClaw / DeepScientist），理由：

- 直接使用腾讯官方 `qq-botpy` SDK，无中间层，调试透明
- OpenAI 兼容 API 调用 DeepSeek v4-pro，支持标准 Function Calling
- 每个工具独立模块，方便理解和扩展
- 所有代码自己掌控，作业报告有据可查
