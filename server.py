import asyncio
import json
from datetime import datetime
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent


async def main():
    server = Server("dummy_mcp")
    
    def get_items():
        items = []
        categories = ["Development", "Design", "Marketing", "Sales", "Support"]
        for i in range(1, 51):
            items.append({
                "id": f"item-{i:03d}",
                "name": f"Item {i}",
                "category": categories[(i - 1) % len(categories)]
            })
        return items
    
    @server.list_tools()
    async def list_tools():
        return [
            Tool(name="get_time", description="Get current time", inputSchema={"type": "object", "properties": {"timezone": {"type": "string"}}}),
            Tool(name="calculate", description="Math calculation", inputSchema={"type": "object", "properties": {"operation": {"type": "string"}, "a": {"type": "number"}, "b": {"type": "number"}}}),
            Tool(name="search_items", description="Search items", inputSchema={"type": "object", "properties": {"query": {"type": "string"}, "limit": {"type": "integer"}, "offset": {"type": "integer"}}}),
            Tool(name="create_item", description="Create item", inputSchema={"type": "object", "properties": {"name": {"type": "string"}, "description": {"type": "string"}, "tags": {"type": "array"}}}),
            Tool(name="format_text", description="Format text", inputSchema={"type": "object", "properties": {"text": {"type": "string"}, "format_type": {"type": "string"}}})
        ]
    
    @server.call_tool()
    async def call_tool(name: str, arguments: dict):
        if name == "get_time":
            now = datetime.now().isoformat()
            tz = arguments.get("timezone", "UTC")
            return [TextContent(type="text", text=json.dumps({"timezone": tz, "time": now}))]
        
        elif name == "calculate":
            op = arguments.get("operation", "")
            a = float(arguments.get("a", 0))
            b = float(arguments.get("b", 0))
            
            if op == "add": result = a + b
            elif op == "subtract": result = a - b
            elif op == "multiply": result = a * b
            elif op == "divide":
                if b == 0: return [TextContent(type="text", text="ERROR: Cannot divide by zero")]
                result = a / b
            else: return [TextContent(type="text", text="ERROR: Unknown operation")]
            
            return [TextContent(type="text", text=json.dumps({"operation": op, "a": a, "b": b, "result": result}))]
        
        elif name == "search_items":
            items = get_items()
            query = arguments.get("query")
            limit = arguments.get("limit", 20)
            offset = arguments.get("offset", 0)
            
            if query:
                query_lower = query.lower()
                items = [i for i in items if query_lower in i["name"].lower()]
            
            total = len(items)
            items = items[offset:offset + limit]
            return [TextContent(type="text", text=json.dumps({"total": total, "count": len(items), "offset": offset, "items": items}))]
        
        elif name == "create_item":
            import random
            item = {
                "id": f"item-{random.randint(100, 999)}",
                "name": arguments.get("name"),
                "description": arguments.get("description"),
                "tags": arguments.get("tags", []),
                "created_at": datetime.now().isoformat()
            }
            return [TextContent(type="text", text=json.dumps(item))]
        
        elif name == "format_text":
            text = arguments.get("text", "")
            fmt = arguments.get("format_type", "")
            
            if fmt == "uppercase": result = text.upper()
            elif fmt == "lowercase": result = text.lower()
            elif fmt == "title": result = text.title()
            elif fmt == "reverse": result = text[::-1]
            else: return [TextContent(type="text", text="ERROR: Unknown format")]
            
            return [TextContent(type="text", text=result)]
        
        return [TextContent(type="text", text="ERROR: Unknown tool")]
    
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())


if __name__ == "__main__":
    asyncio.run(main())
