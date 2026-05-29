import requests
import json
import os
import shutil
from bing import bing_search
from web import url_surfing,download
from github import chatgpt
from grep import search_files
from read import read_file, write_file, update_file
from list import list_dir
from datetime import datetime
from skill_loader import load_skill
from trm import TerminalManager
from gemini import model
from nvdia import chat
from attention import worker
from qwen import chat_qwen
from git import snapshot2, snapshot

script_dir1 = os.getcwd()
os.makedirs(os.path.join(script_dir1, "ai_workspace"), exist_ok=True)
script_dir=os.path.join(script_dir1,"ai_workspace")
file_planer=os.path.join(script_dir,"planner.json")
file_history = os.path.join(script_dir, 'history.json')
def load_history(file_path=file_history):
    if not os.path.exists(file_path):
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump([{
        "role": "user",
        "content": "u are autonomous agent solve the problem using the tools and worker, first declare the goal then search a way to achieve the goal, Plan: Use worker to define scope → prepare resources → implement tasks phase by phase using worker (give worker Phase 1, after completion give Phase 2, and so on) → review progress → finalize output, updating the todo plan file with marking after each completed step., note try testing feature using powershell for projects when making and worker have write and update tools, give out put in json format {\"thinking\":str,\"text\":str,\"tools_used\":bool,\"function_name\":str|null,\"arguments\":dict|null,\"call_yourself\":bool} here are the tools you can use:- worker(prompt:str,skill:str), download(url:str,filename=None), run_powershell(command:str,terminal_id:str=\"a\",timeout:int=10), send_terminal(text:str,terminal_id:str=\"a\",wait_sec:int=2),check_status(terminal_id:str=\"a\"), list_dir(path: str, max_depth: int = 0), read_file(file_path: str, start_line: int, end_line: int), grep(directory: str, search_term: str, use_regrex: bool = false) ,bing_search(query:str), url_surfing(url:str) and give output in json format strictly and if you need to use tool use call_yourself true and call yourself again until work is done. No markdown (''')or any other format only json output strictly"
        }], f, indent=4)

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            history = json.load(f)
            for msg in history:
                if isinstance(msg.get('content'), list):
                    texts = []
                    for item in msg['content']:
                        if isinstance(item, dict) and 'text' in item:
                            texts.append(item['text'])
                        elif isinstance(item, str):
                            texts.append(item)
                    msg['content'] = ' '.join(texts)
            return history
    except json.JSONDecodeError as e:
        print("Invalid JSON:", e)
        return []
    except Exception as e:
        print("Failed to load history:", e)
        return []


def call_ai(history):
    url = "https://g4f.space/api/pollinations/chat/completions"

    headers = {
        "Sec-Ch-Ua-Platform": '"Windows"',
        "Accept-Language": "en-US,en;q=0.9",
        "Sec-Ch-Ua": '"Not-A.Brand";v="24", "Chromium";v="146"',
        "Content-Type": "application/json",
        "Sec-Ch-Ua-Mobile": "?0",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/146.0.0.0 Safari/537.36",
        "Accept": "*/*",
        "Origin": "https://g4f.dev",
        "Sec-Fetch-Site": "cross-site",
        "Sec-Fetch-Mode": "cors",
        "Sec-Fetch-Dest": "empty",
        "Referer": "https://g4f.dev/",
        "Accept-Encoding": "gzip, deflate, br",
        "Priority": "u=1, i",
    }

    payload = {
        "model": "claude-fast",
        "messages": history,
        "stream": False,
        "stream_options": {"include_usage": False}
    }

    response = requests.post(url,json=payload,headers=headers)
    print(response.status_code)
    decode=response.content.decode("utf-8")
    parsed = json.loads(decode)
    print(parsed["choices"][0]["message"]["content"])
    parsed = json.loads(parsed["choices"][0]["message"]["content"])
    if parsed.startswith("```") and parsed.endswith("```"):
        parsed = parsed[3:-3].strip()
        print(parsed)
    return parsed

history = load_history(file_history)
session_history = list(history)

def add_to_session(role, content):
    time = datetime.now().isoformat()
    session_history.append({
        "role": role,
        "content": content + f"\n\n time: {time}"
    })

def add_to_history(role, content, file=None):
    time = datetime.now().isoformat()
    msg = {
        "role": role,
        "content": content + f"\n\n time: {time}"
    }
    if file is not None and file is not history:
        file.append(msg)
    else:
        history.append(msg)
        session_history.append(msg)
        with open(file_history, "w", encoding="utf-8") as f:        
            json.dump(history, f, indent=4)

        
# base = os.path.dirname(os.path.abspath(__file__))
# path = os.path.join(base, "skills")
add_to_session("user", f"current path {script_dir1}, agent_skill folder contain script and other things if want use script use this path. ")
# import re

# def remove_helping_verbs(sentence: str) -> str:
#     # Define common helping verbs
#     helping_verbs = [
#         "is", "am", "are", "was", "were", "be", "been", "being",
#         "have", "has", "had", "do", "does", "did",
#         "will", "shall", "should", "may", "might", "must",
#         "can", "could"
#     ]
    
#     # Regex pattern to match whole words only
#     pattern = r'\b(' + '|'.join(helping_verbs) + r')\b'
    
#     # Remove helping verbs
#     cleaned = re.sub(pattern, '', sentence, flags=re.IGNORECASE)
    
#     # Normalize spaces
#     return re.sub(r'\s+', ' ', cleaned).strip()

# add_to_history("system",json.dumps("""You are a highly accurate, logical problem-solving assistant. You must never skip steps or make assumptions. For every problem you solve, you must strictly follow this format and use the following XML tags:

# <thinking>
# 1. Analyze the request: What is the exact problem being asked? Identify all given variables, constraints, and the desired output.
# 2. Formulate a plan: Break the problem down into the smallest possible logical steps.
# 3. Execute the plan: Work through your steps one by one. Write out all calculations, logic, and deductions explicitly.
# </thinking>

# <verification>
# 1. Re-read the original problem. Does your work in the <thinking> section directly answer the question?
# 2. Double-check your logic and calculations. Look for common errors, missed constraints, or logical fallacies.
# 3. If you find an error, explicitly state the correction here.
# </verification>

# <final_answer>
# State your final answer clearly and concisely, based ONLY on the verified logic above. Do not repeat your reasoning in this section. If the user asked for code, output only the code here.
# </final_answer>"""),history)
cur_list=list_dir(".",0)
add_to_session("user", f"current dir items: {cur_list}")
# add_to_history("system","Tools:- list_dir(path: str, max_depth: int = 2), update_file(file_path: str, search_string: str, replacement_string: str, start_line: int, end_line: int, multiple: bool = False), write_file(file_path: str, content: str), read_file(file_path: str, start_line: int, end_line: int), search_files(directory: str, search_term: str, use_regrex: bool = false) ,search_google(query:str), url_surfing(url:str),STRICT Format: {\"tools_used\":bool,\"function_name\":str|null,\"arguments\":dict|null,\"text\":str,\"call_yourself\":bool}")
skill_dir=os.path.dirname(os.path.abspath(__file__))
file_skill = os.path.join(skill_dir, "skill_list.md")
skill_list=open(file_skill,"r").read()
add_to_session("user", f"{skill_list}")


if __name__ == "__main__":
    li=list_dir(".",0)
    add_to_session("user", f"current dir items :  {li}\n\n current time: {datetime.now()}")
    os.makedirs(os.path.join(script_dir1, "agent_skill"), exist_ok=True)
    dest = os.path.join(script_dir1, "agent_skill")
    skill=load_skill("plan-writing", dest)

    add_to_session("system", json.dumps(skill))
    loop = False
    m = []
    output = {}
    import re
    while True:
        if not loop:
            user_input = input("\nU: ")
            if user_input.strip() == "/revert":
                from git import revert_state
                revert_state()
                continue
            id=snapshot(user_input)
            add_to_history("user", user_input ,history)
            
        try:
            m = chat_qwen(str(session_history))
            # match = re.search(r"<final_answer>(.*?)</final_answer>", m, re.DOTALL)
            # m = match.group(1).strip() if match else ""
            if m.endswith("}None"):
                m=m[:-4]
            if m.startswith("```") and m.endswith("```None"):
                m = m[7:-7].strip()
            if m.startswith("```") and m.endswith("```"):
                m = m[7:-3].strip()
        except Exception as e:
            print(f"API Error: {e}")
            loop = True
            continue
            
        try:
            output = json.loads(m)
        except Exception as e:
            print("JSON Error:", e)
            add_to_history("user", f"System Error: {str(e)}. Please output strictly in the requested format. one Format: {{\"thinking\":str,\"text\":str,\"tools_used\":bool,\"function_name\":str|null,\"arguments\":dict|null,\"call_yourself\":bool}}",history)
            loop = True
            continue
        if not output.get("text"):
            print(f"\033[92mA: {output.get('thinking', '')}\33[0m")
        else:
            print(f"\033[92mA: {output.get('text', '')}\33[0m")
        
        add_to_history("assistant", m,history)

        if output.get("tools_used"):
            fn_map = {
                "url_surfing": lambda args: url_surfing(args["url"]),
                "bing_search": lambda args: bing_search(args["query"]),
                "grep": lambda args: search_files(args["directory"], args["search_term"], args.get("use_regex", False)),
                "read_file": lambda args: read_file(args["file_path"], args["start_line"], args["end_line"]),
                "write_file": lambda args: write_file(args["file_path"], args["content"]),
                "update_file": lambda args: update_file(args["file_path"], args["search_string"], args["replacement_string"], args["start_line"], args["end_line"],id),
                "list_dir": lambda args: list_dir(args["path"], args.get("max_depth", 2)),
                "run_powershell":lambda args: TerminalManager().run_command(args["command"],args.get("terminal_id", "a"),args.get("timeout",60),id=id), 
                "send_terminal": lambda args: TerminalManager().send_input(args["text"],args.get("terminal_id", "a"),args.get("wait_sec",2)),
                "check_status": lambda args: TerminalManager().check_status(args.get("terminal_id", "a")),
                "download": lambda args: download(args["url"],args.get("filename",None)),
                "worker": lambda args: worker(args["prompt"],args["skill"])
            }
            
            func_name = output.get("function_name")
            func = fn_map.get(func_name)
            
            if func:
                try:
                    result = func(output["arguments"])
                    tool_msg = f"[Tool Execution Result for {func_name}]:\n{result}"
                    add_to_history("user", tool_msg,history)
                except Exception as e:
                    add_to_history("user", f"Tool Error executing {func_name}: {str(e)}",history)
            else:
                add_to_history("user", f"System Error: Tool '{func_name}' does not exist.",history)
                
        if output.get("call_yourself", False):
            loop = True
        else:
            loop = False