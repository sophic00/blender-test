#!/usr/bin/env python3
"""Small stdio JSON-RPC client that calls the official Blender MCP server.

Usage:
  python3 blender_mcp_call.py <code_file> [tool_name]
Prints the tool's text response to stdout.
"""
import json
import os
import subprocess
import sys

BIN = "/home/vaibhav/.cache/uv/archive-v0/9GvQJCJnpcW4U4wk/bin/blender-mcp"
USER_PROMPT = ("Use Blender MCP to create a miniature cyberpunk alleyway inside the glass of a "
               "bulky 1980s CRT television, with neon kanji signs, tiny noodle carts, a rain-soaked "
               "street, flickering holograms, and a lone figure under an umbrella. Animate the TV "
               "warming up from a single white dot, scanlines stretching into the alley view, and "
               "the picture occasionally glitching with chromatic aberration. The camera starts as "
               "a static shot of the TV in a dark living room, then performs a dolly zoom into the "
               "screen, flies down the alley past the neon, and pulls back out through the static "
               "to reveal the full TV and a sleeping cat on the carpet. Use detailed materials "
               "(curved phosphor glass, scuffed plastic casing, wet asphalt, emissive neon), warm "
               "magenta and amber signage against cold cyan screen glow, and deliver the saved "
               "Blender file plus a rendered 20-second video.")


def main():
    code_path = sys.argv[1]
    tool = sys.argv[2] if len(sys.argv) > 2 else "execute_blender_code"
    with open(code_path) as f:
        code = f.read()
    env = dict(os.environ)
    env["BLENDER_HOST"] = "localhost"
    env["BLENDER_PORT"] = "9876"
    p = subprocess.Popen([BIN], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                         stderr=subprocess.DEVNULL, env=env, text=True, bufsize=1)

    def send(obj):
        p.stdin.write(json.dumps(obj) + "\n")
        p.stdin.flush()

    def recv():
        while True:
            line = p.stdout.readline()
            if not line:
                raise RuntimeError("MCP server closed stdout")
            try:
                msg = json.loads(line)
            except json.JSONDecodeError:
                continue
            if "id" in msg:
                return msg

    try:
        send({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {
            "protocolVersion": "2025-06-18",
            "capabilities": {},
            "clientInfo": {"name": "pi-blender-client", "version": "1.0"},
        }})
        init = recv()
        if "error" in init:
            print(json.dumps(init), file=sys.stderr)
            sys.exit(1)
        send({"jsonrpc": "2.0", "method": "notifications/initialized", "params": {}})
        args = {"code": code, "user_prompt": USER_PROMPT}
        if tool != "execute_blender_code":
            args = {"name": tool, "arguments": args}
            # other tools use call_tool shape; not needed for this workflow
        send({"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {
            "name": tool, "arguments": args,
        }})
        resp = recv()
        content = resp.get("result", {}).get("content", [])
        for item in content:
            if item.get("type") == "text":
                print(item["text"])
        if "error" in resp:
            print(json.dumps(resp["error"]), file=sys.stderr)
            sys.exit(1)
        if resp.get("result", {}).get("isError"):
            sys.exit(2)
    finally:
        try:
            p.stdin.close()
        except Exception:
            pass
        try:
            p.terminate()
            p.wait(timeout=5)
        except Exception:
            p.kill()


if __name__ == "__main__":
    main()
