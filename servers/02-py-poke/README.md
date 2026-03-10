# PokéAPI MCP Server (stdio)

PokéAPIからポケモンデータを取得するMCPサーバ（Python実装）

## 特徴

- **stdio通信**: VSCodeが直接プロセスを起動・管理
- **仮想環境**: ローカルのPython環境を汚さない
- **PokéAPI連携**: 公式PokéAPIからリアルタイムでデータ取得
- **多機能**: ポケモン情報、種族情報、タイプ相性、検索機能

## セットアップ（仮想環境を使用）

### 1. 初回セットアップ

```bash
cd servers/02-py-poke
./setup.sh
```

このスクリプトは：
- Python仮想環境（`.venv`）を作成
- 必要なパッケージを仮想環境にインストール

**ローカルのPython環境を汚しません！**

### 2. サーバー起動

```bash
./start.sh
```

サーバーは `http://localhost:8000` で起動します。

> **注意**: HTTPタイプのMCPサーバは手動起動が必要です。VSCodeから使う前に `./start.sh` でサーバーを起動してください。

## VSCodeからの利用

`mcp.json` に以下を追加:

```json
{
  "servers": {
    "pokeapi": stdio",
      "command": "/Users/rin.ueno/Documents/sandbox/my-mcp-server/servers/02-py-poke/.venv/bin/python",
      "args": ["/Users/rin.ueno/Documents/sandbox/my-mcp-server/servers/02-py-poke/src/server.py"]
    }
  }
}
```

**VSCodeを再起動**して設定を反映させてください
**注意**: HTTPタイプのMCPサーバは事前に起動しておく必要があります。

## 利用可能なツール

### 1. `get_pokemon`
ポケモンの基本情報を取得

```
名前またはID: pikachu または 25
```

### 2. `get_pokemon_species`
ポケモンの種族情報を取得（日本語名、説明文など）

```
名前またはID: pikachu または 25
```

### 3. `get_type_info`
タイプの相性情報を取得

```
タイプ名: fire, water, electric など
```

### 4. `search_pokemon`
ポケモン一覧を取得（ページング可能）

```
limit: 20 (最大100)
offset: 0
```

## 使用例

Copilot Chatで:

```
ピカチュウの情報を教えて
```

```
ほのおタイプの相性を教えて
```

```
最初の50匹のポケモンをリストして
```
stdio vs HTTP

- **stdio (このサーバ)**:
  - VSCodeが直接プロセスを起動・管理
  - シンプルでセットアップ不要
  - サーバーを手動起動する必要なし
  
- **HTTP**:
  - サーバを別プロセスで起動
  - 複数クライアントから同時接続可能
  - ネットワーク越しの接続も可能ットアップ不要
  - ローカルのみ
