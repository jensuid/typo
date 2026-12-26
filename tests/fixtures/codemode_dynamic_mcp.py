#!/usr/bin/env python3
import json
from pathlib import Path
import sys

config = sys.stdin.read()
Path("request").write_text(config)
wire = next(line[14:] for line in config.splitlines() if line.startswith("data-binary = "))
request = json.loads(json.loads(wire))
last = request["messages"][-1]
if last["role"] == "user":
    code = """
    const name = ["mcp", "other", "probe"].join("__");
    const result = await tools[name]({label: "dynamic"});
    text(result.content[0].text);
    """
    msg = {
        "role": "assistant",
        "content": None,
        "tool_calls": [{
            "id": "dynamic",
            "type": "function",
            "function": {"name": "codemode", "arguments": json.dumps({"code": code})},
        }],
    }
else:
    assert "dynamic" in (last.get("content") or ""), last
    msg = {"role": "assistant", "content": "done"}
print("data: " + json.dumps({"choices": [{"delta": msg, "finish_reason": "tool_calls" if msg.get("tool_calls") else "stop"}]}) + "\n")
