# local mcp test

## 概要

ローカルMCPサーバをVSCodeから利用する検証

## サーバ一覧

| # | ディレクトリ | 言語 | 内容 |
|---|---|---|---|
| 01 | `servers/01-ts-jp-weather` | TypeScript (Node.js) | 日本の天気予報を取得するMCPサーバ |
| 02 | `servers/02-py-poke` | Python | PokéAPIからポケモンデータを取得するMCPサーバ |

---

## 01 - 日本天気予報サーバ (TypeScript)

### ファイル構成

```
servers/01-ts-jp-weather/
├── src/index.ts        # MCPサーバ本体
├── build/index.js      # コンパイル済みファイル
├── package.json        # ビルドコマンド (npm run build)
└── tsconfig.json
```

### セットアップ

```bash
cd servers/01-ts-jp-weather
npm install
npm run build
```

### mcp.json への追加

```json
{
  "servers": {
    "japan-weather-forecast": {
      "type": "stdio",
      "command": "node",
      "args": ["/path/to/my-mcp-server/servers/01-ts-jp-weather/build/index.js"]
    }
  }
}
```

---

## 02 - PokéAPI サーバ (Python)

### ファイル構成

```
servers/02-py-poke/
├── src/stdio_server.py  # MCPサーバ本体
├── setup.sh             # 初回セットアップ (仮想環境の作成・パッケージインストール)
├── start.sh             # サーバ起動
├── requirements.txt     # 依存パッケージ
└── .venv/               # Python仮想環境 (setup.sh 実行後に生成)
```

### セットアップ

```bash
cd servers/02-py-poke
./setup.sh   # 初回のみ
```

### mcp.json への追加

```json
{
  "servers": {
    "pokeapi": {
      "type": "stdio",
      "command": "/path/to/my-mcp-server/servers/02-py-poke/.venv/bin/python",
      "args": ["/path/to/my-mcp-server/servers/02-py-poke/src/stdio_server.py"]
    }
  }
}
```

---

## mcp.json の場所

Macユーザの場合：

```
~/Library/Application Support/Code/User/mcp.json
```

コマンドパレット（`Cmd+Shift+P`）から `mcp` と検索し、「ユーザ構成を開く」を選択することでも開ける。

