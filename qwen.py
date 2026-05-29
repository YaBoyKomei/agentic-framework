import requests
import json

def chat_qwen(prompt):
    url = "https://chat.qwen.ai/api/v2/chat/completions?chat_id=ff588817-87ec-45e9-b32e-132c5ccc9e4e"

    headers = { #header here form qweb web
    }

    payload = {
        "stream": True,
        "version": "2.1",
        "incremental_output": True,
        "chat_id": "ff588817-87ec-45e9-b32e-132c5ccc9e4e",
        "chat_mode": "normal",
        "model": "qwen3.6-plus",
        "parent_id": "1c7e8dab-cbaf-4bb3-a0e6-4c4e2af3a676",
        "messages": [
            {
                "fid": "396f55ec-5840-4b1f-88d4-d5a6fbc4c577",
                "parentId": "1c7e8dab-cbaf-4bb3-a0e6-4c4e2af3a676",
                "childrenIds": ["ef1d3bb3-004a-4ff8-a9c0-09bcb2e3af14"],
                "role": "user",
                "content": prompt,
                "user_action": "chat",
                "files": [],
                "timestamp": 1777877003,
                "models": ["qwen3.6-max-preview"],
                "chat_type": "t2t",
                "feature_config": {
                    "thinking_enabled": False,
                    "output_schema": "phase",
                    "research_mode": "normal",
                    "auto_thinking": False,
                    "thinking_mode": "Auto",
                    "thinking_format": "summary",
                    "auto_search": True,
                },
                "extra": {"meta": {"subChatType": "web_dev"}},
                "sub_chat_type": "web_dev",
                "parent_id": "1c7e8dab-cbaf-4bb3-a0e6-4c4e2af3a676",
            }
        ],
        "timestamp": 1777877003,
    }

    response = requests.post(url, headers=headers, json=payload, stream=True)

    print(f"thinking...")
    out=[]
    if response.ok:
        for line in response.iter_lines():
            if line:
                decoded = line.decode("utf-8")
                if decoded.startswith("data:"):
                    data_str = decoded[5:].strip()
                    if data_str == "[DONE]":
                        break
                    try:
                        data = json.loads(data_str)
                        choices = data.get("choices", [])
                        for choice in choices:
                            delta = choice.get("delta", {})
                            content = delta.get("content", "")
                            if content:
                                out.append(content)
                    except json.JSONDecodeError:
                        pass
        print()

    else:
        print(f"Error: {response.text}")
    return "".join(out)