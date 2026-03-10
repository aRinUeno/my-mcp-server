#!/bin/bash
# 仮想環境のセットアップスクリプト

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "🔧 仮想環境をセットアップ中..."

# 仮想環境が存在しない場合は作成
if [ ! -d ".venv" ]; then
    echo "📦 仮想環境を作成..."
    python3 -m venv .venv
fi

# 仮想環境をアクティベート
echo "activate ..."
source .venv/bin/activate

# 依存関係をインストール
echo "install dependencies ..."
pip install --upgrade pip
pip install -r requirements.txt

echo "✨ setup complete!"
echo ""
echo "To start the server:"
echo "  ./start.sh"
