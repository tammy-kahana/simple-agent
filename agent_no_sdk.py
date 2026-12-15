"""אייגנט פשוט - בלי SDK: פנייה ישירה ל-API של Claude דרך HTTP."""
import truststore
truststore.inject_into_ssl()  # פתרון לשגיאת ה-SSL של נטפרי

import os
import requests
from dotenv import load_dotenv
from shared import MODEL, MAX_STEPS, SYSTEM_PROMPT, TOOLS, run_tool, chat

load_dotenv()

API_URL = "https://api.anthropic.com/v1/messages"
HEADERS = {
    "x-api-key": os.environ["ANTHROPIC_API_KEY"],
    "anthropic-version": "2023-06-01",
    "content-type": "application/json",
}


def ask_claude(messages):
    """שולח את השיחה ל-Claude ומחזיר את התשובה כ-JSON."""
    body = {
        "model": MODEL,
        "max_tokens": 1024,
        "system": SYSTEM_PROMPT,
        "tools": TOOLS,
        "messages": messages,
    }
    response = requests.post(API_URL, headers=HEADERS, json=body, timeout=60)
    response.raise_for_status()
    return response.json()


def run_agent(question):
    messages = [{"role": "user", "content": question}]
    for _ in range(MAX_STEPS):
        reply = ask_claude(messages)
        messages.append({"role": "assistant", "content": reply["content"]})

        # אם Claude לא ביקש כלי - זו התשובה הסופית
        if reply["stop_reason"] != "tool_use":
            return "".join(b["text"] for b in reply["content"] if b["type"] == "text")

        # Claude ביקש כלי/ים - מפעילים ומחזירים לו את התוצאות
        results = []
        for block in reply["content"]:
            if block["type"] == "tool_use":
                results.append({
                    "type": "tool_result",
                    "tool_use_id": block["id"],
                    "content": run_tool(block["name"], block["input"]),
                })
        messages.append({"role": "user", "content": results})
    return "הגעתי למספר הצעדים המקסימלי."


if __name__ == "__main__":
    chat(run_agent)
