#!/bin/bash
# サーバー起動スクリプト（仮想環境を使用）

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# 仮想環境が存在しない場合はセットアップを促す
if [ ! -d ".venv" ]; then
    echo "❌ 仮想環境が見つかりません"
    echo "まず setup.sh を実行してください:"
    echo "  ./setup.sh"
    exit 1
fi

# 仮想環境をアクティベート
source .venv/bin/activate

# サーバー起動
echo "🚀 PokéAPI MCP Server を起動中..."
python src/server.py
