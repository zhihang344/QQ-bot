#!/bin/bash
# QQ Bot 启动脚本
set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

cd "$PROJECT_DIR"

PYTHON=/home/jackpot/miniconda3/envs/qq_bot/bin/python3

# 检查 .env 文件
if [ ! -f ".env" ]; then
    echo "错误: .env 文件不存在！"
    echo "请复制 .env.example 为 .env 并填入配置："
    echo "  cp .env.example .env"
    echo "  vim .env"
    exit 1
fi

echo "启动 QQ Bot..."
exec "$PYTHON" main.py
