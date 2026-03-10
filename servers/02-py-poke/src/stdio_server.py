#!/usr/bin/env python3
"""
PokéAPI MCP Server (stdio)
PokéAPIからポケモンデータを取得するMCPサーバ
"""

import asyncio
import httpx
from typing import Any
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

# PokéAPI Base URL
POKEAPI_BASE = "https://pokeapi.co/api/v2"

# MCPサーバインスタンス
mcp_server = Server("pokeapi-server")


@mcp_server.list_tools()
async def list_tools() -> list[Tool]:
    """利用可能なツール一覧を返す"""
    return [
        Tool(
            name="get_pokemon",
            description="指定したポケモンの詳細情報を取得します（名前またはID）",
            inputSchema={
                "type": "object",
                "properties": {
                    "name_or_id": {
                        "type": "string",
                        "description": "ポケモンの名前（英語、小文字）またはID番号"
                    }
                },
                "required": ["name_or_id"]
            }
        ),
        Tool(
            name="get_pokemon_species",
            description="ポケモンの種族情報を取得します（日本語名、説明文など）",
            inputSchema={
                "type": "object",
                "properties": {
                    "name_or_id": {
                        "type": "string",
                        "description": "ポケモンの名前（英語、小文字）またはID番号"
                    }
                },
                "required": ["name_or_id"]
            }
        ),
        Tool(
            name="get_type_info",
            description="ポケモンのタイプ情報を取得します（相性、そのタイプのポケモン一覧など）",
            inputSchema={
                "type": "object",
                "properties": {
                    "type_name": {
                        "type": "string",
                        "description": "タイプ名（例: fire, water, grass など英語小文字）"
                    }
                },
                "required": ["type_name"]
            }
        ),
        Tool(
            name="search_pokemon",
            description="ポケモン一覧を取得します（limit, offsetでページング可能）",
            inputSchema={
                "type": "object",
                "properties": {
                    "limit": {
                        "type": "number",
                        "description": "取得件数（デフォルト20、最大100）",
                        "default": 20
                    },
                    "offset": {
                        "type": "number",
                        "description": "開始位置（デフォルト0）",
                        "default": 0
                    }
                }
            }
        )
    ]


@mcp_server.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    """ツール呼び出しを処理"""
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            if name == "get_pokemon":
                name_or_id = arguments.get("name_or_id", "").lower()
                response = await client.get(f"{POKEAPI_BASE}/pokemon/{name_or_id}")
                response.raise_for_status()
                data = response.json()
                
                # 基本情報を抽出
                result = {
                    "id": data["id"],
                    "name": data["name"],
                    "height": data["height"],
                    "weight": data["weight"],
                    "types": [t["type"]["name"] for t in data["types"]],
                    "abilities": [a["ability"]["name"] for a in data["abilities"]],
                    "base_stats": {stat["stat"]["name"]: stat["base_stat"] for stat in data["stats"]}
                }
                
                return [TextContent(
                    type="text",
                    text=f"ポケモン情報:\n```json\n{format_json(result)}\n```"
                )]
            
            elif name == "get_pokemon_species":
                name_or_id = arguments.get("name_or_id", "").lower()
                response = await client.get(f"{POKEAPI_BASE}/pokemon-species/{name_or_id}")
                response.raise_for_status()
                data = response.json()
                
                # 日本語名を取得
                ja_names = [n for n in data.get("names", []) if n["language"]["name"] == "ja"]
                ja_name = ja_names[0]["name"] if ja_names else "不明"
                
                # 日本語説明文を取得
                ja_texts = [t for t in data.get("flavor_text_entries", []) if t["language"]["name"] == "ja"]
                ja_text = ja_texts[0]["flavor_text"].replace("\n", " ") if ja_texts else "説明なし"
                
                result = {
                    "id": data["id"],
                    "name": data["name"],
                    "japanese_name": ja_name,
                    "description": ja_text,
                    "generation": data["generation"]["name"],
                    "is_legendary": data.get("is_legendary", False),
                    "is_mythical": data.get("is_mythical", False)
                }
                
                return [TextContent(
                    type="text",
                    text=f"種族情報:\n```json\n{format_json(result)}\n```"
                )]
            
            elif name == "get_type_info":
                type_name = arguments.get("type_name", "").lower()
                response = await client.get(f"{POKEAPI_BASE}/type/{type_name}")
                response.raise_for_status()
                data = response.json()
                
                # 日本語名を取得
                ja_names = [n for n in data.get("names", []) if n["language"]["name"] == "ja"]
                ja_name = ja_names[0]["name"] if ja_names else type_name
                
                result = {
                    "name": data["name"],
                    "japanese_name": ja_name,
                    "double_damage_to": [t["name"] for t in data["damage_relations"]["double_damage_to"]],
                    "half_damage_to": [t["name"] for t in data["damage_relations"]["half_damage_to"]],
                    "no_damage_to": [t["name"] for t in data["damage_relations"]["no_damage_to"]],
                    "double_damage_from": [t["name"] for t in data["damage_relations"]["double_damage_from"]],
                    "half_damage_from": [t["name"] for t in data["damage_relations"]["half_damage_from"]],
                    "no_damage_from": [t["name"] for t in data["damage_relations"]["no_damage_from"]],
                }
                
                return [TextContent(
                    type="text",
                    text=f"タイプ情報:\n```json\n{format_json(result)}\n```"
                )]
            
            elif name == "search_pokemon":
                limit = min(int(arguments.get("limit", 20)), 100)
                offset = int(arguments.get("offset", 0))
                response = await client.get(f"{POKEAPI_BASE}/pokemon?limit={limit}&offset={offset}")
                response.raise_for_status()
                data = response.json()
                
                result = {
                    "count": data["count"],
                    "next": data["next"],
                    "previous": data["previous"],
                    "results": data["results"]
                }
                
                return [TextContent(
                    type="text",
                    text=f"ポケモン一覧:\n```json\n{format_json(result)}\n```"
                )]
            
            else:
                return [TextContent(
                    type="text",
                    text=f"エラー: 不明なツール '{name}'"
                )]
                
        except httpx.HTTPStatusError as e:
            return [TextContent(
                type="text",
                text=f"APIエラー: {e.response.status_code} - {e.response.text}"
            )]
        except Exception as e:
            return [TextContent(
                type="text",
                text=f"エラー: {str(e)}"
            )]


def format_json(data: dict) -> str:
    """JSONを見やすくフォーマット"""
    import json
    return json.dumps(data, ensure_ascii=False, indent=2)


async def main():
    """サーバーを起動"""
    async with stdio_server() as (read_stream, write_stream):
        await mcp_server.run(
            read_stream,
            write_stream,
            mcp_server.create_initialization_options()
        )


if __name__ == "__main__":
    import sys
    import logging
    
    # エラーログを stderr に出力（stdioは stdin/stdout を使用）
    logging.basicConfig(
        level=logging.INFO,
        stream=sys.stderr,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    asyncio.run(main())
