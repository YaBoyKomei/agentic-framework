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
from qwen import chat_qwen
from git import snapshot2, snapshot


script_dir1=os.getcwd()
os.makedirs(os.path.join(script_dir1, "ai_workspace"), exist_ok=True)
script_dir=os.path.join(script_dir1,"ai_workspace")
file_planer=os.path.join(script_dir,"planner.json")
def load_history(file_path="history.json"):
    if not os.path.exists(file_path):
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump([{
        "role": "system",
        "content": "System: you are AI asistant that will do anything when asked and solve the task using the tools, when writing code test every feature using script in powershell. Strict JSON output ONLY no ''' '''' only when code. No markdown/filler. Tools:- download(url:str,filename=None), run_powershell(command:str,terminal_id:str=\"a\"), send_terminal(text:str,terminal_id:str=\"a\",wait_sec:int=2),check_status(terminal_id:str=\"a\"), list_dir(path: str, max_depth: int = 0), update_file(file_path: str, search_string: str, replacement_string: str, start_line: int, end_line: int), write_file(file_path: str, content: str), read_file(file_path: str, start_line: int, end_line: int), grep(directory: str, search_term: str, use_regrex: bool = false) ,bing_search(query:str), url_surfing(url:str),STRICT Format: {\"tools_used\":bool,\"function_name\":str|null,\"arguments\":dict|null,\"text\":str,\"thought\":str,\"call_yourself\":bool} # when summary false, links will be returned Ex: U:\"Search AI\" A:{\"tools_used\":true,\"function_name\":\"url_surfing\",\"arguments\":{\"url\"},\"text\":\"Searching\",\"thought\":\"i have to search\",\"call_yourself\":true} even answering use format strictly and  use call_yourself to call yoursel again untill work is done"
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
        return []\
        

def add_to_session(role, content):
    session_history.append({
        "role": role,
        "content": content
    })

def add_to_history(role, content, file=None):
    msg = {
        "role": role,
        "content": content
    }
    if file is not None and file is not history:
        file.append(msg)
    else:
        history.append(msg)
        session_history.append(msg)
        with open(file_planer, "w", encoding="utf-8") as f:
            json.dump(history, f, indent=4)
   
        
history = load_history(file_planer)
session_history = list(history)

# add_to_session("user", f"current path {script_dir1} and worker_skill folder contain scripts if available in skill use this path and dont set false to call_yourself until the work is done.")
import re

def remove_helping_verbs(sentence: str) -> str:
    # Define common helping verbs
    helping_verbs = [
        "is", "am", "are", "was", "were", "be", "been", "being",
        "have", "has", "had", "do", "does", "did",
        "will", "shall", "should", "may", "might", "must",
        "can", "could"
    ]
    
    # Regex pattern to match whole words only
    pattern = r'\b(' + '|'.join(helping_verbs) + r')\b'
    
    # Remove helping verbs
    cleaned = re.sub(pattern, '', sentence, flags=re.IGNORECASE)
    
    # Normalize spaces
    return re.sub(r'\s+', ' ', cleaned).strip()
time=datetime.now()
cur_list=list_dir(".",0)

add_to_session("system", f"current dir items: {cur_list} \n\n time {time}")
history1 = list(history)
session_history1 = list(session_history)
s = 0
def worker(input, skill):
    global s, history, session_history
    add_to_session("user", f"current path {script_dir1} and worker_skill folder contain scripts if available in skill use this path and dont set false to call_yourself until the work is done.")
    skilled = load_skill(skill, ".\\worker_skill")
    add_to_session("system", json.dumps(skilled))
    loop = False
    m = []
    output = {}
    input = str(input if input!="" else "")
    while True:
        if not loop:
            if s == 1:
                history.clear()
                history.extend(history1)
                session_history.clear()
                session_history.extend(session_history1)
            if input != "":
                user_input = "\nU:" + input
                add_to_history("user", user_input, history)
            if input == "":
                print(history[-1])
                s = 1
                return history[-1]
            
            
        try:
            m = chat_qwen(str(session_history))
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
            add_to_history("user", f"System Error: {str(e)}. Please output strictly in the requested JSON format. Format: {{\"tools_used\":bool,\"function_name\":str|null,\"arguments\":dict|null,\"text\":str,\"thought\":str,\"call_yourself\":bool}}",history)
            loop = True
            continue
        print(output)
        if not output.get("text"):
            print(f"\033[93mworker: {output.get('thought', '')}\33[0m")
        else:
            print(f"\033[93mworker: {output.get('text', '')}\33[0m")
        
        add_to_history("assistant", m,history)

        if output.get("tools_used"):
            fn_map = {
                "url_surfing": lambda args: url_surfing(args["url"]),
                "search_google": lambda args: search_google(args["query"]),
                "grep": lambda args: search_files(args["directory"], args["search_term"], args.get("use_regex", False)),
                "read_file": lambda args: read_file(args["file_path"], args["start_line"], args["end_line"]),
                "write_file": lambda args: write_file(args["file_path"], args["content"]),
                "update_file": lambda args: update_file(args["file_path"], args["search_string"], args["replacement_string"], args["start_line"], args["end_line"], args.get("multiple", False)),
                "list_dir": lambda args: list_dir(args["path"], args.get("max_depth", 2)),
                "run_powershell":lambda args: TerminalManager().run_command(args["command"],args.get("terminal_id", "a"),args.get("timeout", 10)),
                "send_terminal": lambda args: TerminalManager().send_input(args["text"],args.get("terminal_id", "a"),args.get("wait_sec",2)),
                "check_status": lambda args: TerminalManager().check_status(args.get("terminal_id", "a")),
                "download": lambda args: download(args["url"],args.get("filename",None)),
            }
            
            func_name = output.get("function_name")
            func = fn_map.get(func_name)
            
            if func:
                try:
                    result = func(output["arguments"])
                    tool_msg = f"[Tool Execution Result for {func_name}]:\n{result}"
                    add_to_history("tools", tool_msg,history)
                except Exception as e:
                    add_to_history("user", f"Tool Error executing {func_name}: {str(e)}",history)
            else:
                add_to_history("user", f"System Error: Tool '{func_name}' does not exist.",history)
                
        if output.get("call_yourself", False):
            loop = True
            input=""
        else:
            loop = False
            input = ""

