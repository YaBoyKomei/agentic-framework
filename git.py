from InquirerPy import inquirer
import json
import shutil
import uuid
import os
import time

def lines(path):
    try:
        with open(path, 'r', encoding='utf-8') as file:
            return str(sum(1 for _ in file))+" lines"
    except UnicodeDecodeError:
        return "binary file"
    except (PermissionError, FileNotFoundError, OSError):
        return "unknown"

def items(dir):
    count = 0
    for root, dirs, files in os.walk(dir):
        count += len(dirs) + len(files)
    return count

def get_all_files(directory="."):
    files_list = []
    ignore_dirs = {".git", "__pycache__", "ai_workspace", "node_modules", ".vscode"}
    for root, dirs, files in os.walk(directory):
        dirs[:] = [d for d in dirs if d not in ignore_dirs]
        for f in files:
            full_path = os.path.normpath(os.path.join(root, f))
            files_list.append(full_path)
    return files_list

def list_dir(path, max_depth=0):

    def list_directories(paths,current=0):
        if current > max_depth:
            return []
        tree=[]
        try:
            with os.scandir(paths) as entries:
                sorted_entries = sorted(entries, key=lambda e: (not e.is_dir(), e.name.lower()))
                indent="  " * current
                for entry in sorted_entries:
                    if entry.is_dir():
                        tree.append(f"{indent}-{entry.name}- {len(os.listdir(entry.path))} items/")
                        sub_tree=list_directories(entry.path,current+1)
                        tree.extend(sub_tree)
                    elif entry.is_file():
                        number=lines(entry.path) if lines(entry.path) != "binary file" else "binary file"
                        tree.append(f"{indent}-{entry.name} <{number}>")
        except (PermissionError, FileNotFoundError, OSError):
            pass
        return tree
    lists="\n".join(list_directories(path))
    return lists

def snapshot(input):
    id= str(uuid.uuid4())
    li=list_dir(".",3)
    tree_files = get_all_files(".")
    if os.path.exists("ai_workspace/snapshot.json"):
        if os.path.getsize("ai_workspace/snapshot.json") == 0:
                data = []
        else:
            with open("ai_workspace/snapshot.json", "r") as f:
                data = json.load(f)
    else:
        data = []
    json_data={ "id": id, "inp": input, "snapshot_dir": li, "tree": tree_files }
    data.append(json_data)
    with open("ai_workspace/snapshot.json","w") as f:
        json.dump(data, f, indent=4)
    return id

def snapshot2(id, file_path, operation):
    cur = os.getcwd()
    abs_file_path = os.path.join(cur, file_path)

    if os.path.exists("ai_workspace/snapshot.json") and os.path.getsize("ai_workspace/snapshot.json") > 0:
        with open("ai_workspace/snapshot.json", "r") as f:
            data = json.load(f)
    else:
        data = []

    target_item = None
    for item in data:
        if item["id"] == id:
            target_item = item
            break
            
    if target_item:
        if "snapshots_content" not in target_item:
            target_item["snapshots_content"] = []
        
        if any(snap["path"] == abs_file_path for snap in target_item["snapshots_content"]):
            return

    if os.path.exists(abs_file_path):
        cp = os.path.join(cur, "store.temp")
        shutil.copyfile(abs_file_path, cp)
        with open(cp, "r", encoding="utf-8") as f:
            content = f.read()
        os.remove(cp)
    else:
        content = None

    snapshot_data = {
        "path": abs_file_path,
        "operation": operation,
        "content": content
    }

    if target_item:
        target_item["snapshots_content"].append(snapshot_data)
        with open("ai_workspace/snapshot.json", "w") as f:
            json.dump(data, f, indent=4)



def revert_state():
    if not os.path.exists("ai_workspace/snapshot.json") or os.path.getsize("ai_workspace/snapshot.json") == 0:
        print("No snapshots available.")
        return

    with open("ai_workspace/snapshot.json", "r") as f:
        data = json.load(f)

    if not data:
        print("No snapshots available.")
        return

    choices = [{"name": item["inp"], "value": item["id"]} for item in data]

    selection = inquirer.select(
        message="Revert to state before:",
        choices=choices).execute()
    
    idx = next((i for i, item in enumerate(data) if item["id"] == selection), None)
    if idx is None:
        return
        
    target_tree = set(data[idx].get("tree", []))
    current_tree = set(get_all_files("."))
    
    files_to_delete = current_tree - target_tree
    for file_to_del in files_to_delete:
        if os.path.exists(file_to_del):
            try:
                os.remove(file_to_del)
                print(f"Removed created file: {file_to_del}")
            except OSError:
                print(f"Failed to remove file: {file_to_del}")
        
    for i in range(len(data)-1, idx-1, -1):
        item = data[i]
        if "snapshots_content" in item:
            for snap in reversed(item["snapshots_content"]):
                path = snap["path"]
                content = snap["content"]
                if content is not None:
                    try:
                        os.makedirs(os.path.dirname(path), exist_ok=True)
                        with open(path, "w", encoding="utf-8") as f:
                            f.write(content)
                        print(f"Restored file: {path}")
                    except OSError:
                        print(f"Failed to restore file: {path}")
                    
    new_data = data[:idx]
    with open("ai_workspace/snapshot.json", "w") as f:
        json.dump(new_data, f, indent=4)
        
    print("Revert complete.")

