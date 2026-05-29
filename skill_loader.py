import os
from pathlib import Path
import shutil

def load_skill(skill, dest):
    def skill_loader(skill, dest):
        direc=os.path.dirname(os.path.abspath(__file__))
        src = os.path.join(direc, "skills", skill)
        dest = os.path.normpath(dest)
        if os.path.isdir(dest):
            shutil.rmtree(dest)
        shutil.copytree(
            src, 
            dest,
            ignore=shutil.ignore_patterns('__pycache__', '*.pyc'),
            dirs_exist_ok=True 
        )
        
        return 'skill loaded'
    def lines(path):
        try:
            with open(path, 'r', encoding='utf-8') as file:
                return str(sum(1 for _ in file)) + " lines"
        except UnicodeDecodeError:
            return "binary file"
        except (PermissionError, FileNotFoundError, OSError):
            return "unknown"

    def list_directories(paths, current=0):
        tree = []
        try:
            with os.scandir(paths) as entries:
                sorted_entries = sorted(entries, key=lambda e: (not e.is_dir(), e.name.lower()))
                indent = "  " * current
                for entry in sorted_entries:
                    if entry.is_dir():
                        tree.append(f"{indent}-{entry.name}/")
                        sub_tree = list_directories(entry.path, current + 1)
                        tree.extend(sub_tree)
                    elif entry.is_file():
                        number = lines(entry.path)
                        tree.append(f"{indent}-{entry.name} <{number}>")
        except (PermissionError, FileNotFoundError, OSError):
            pass
        return tree
    
    skill_loader(skill, dest)
    dest = os.path.normpath(dest)
    with open(os.path.join(dest, "SKILL.md"), "r", encoding="utf-8") as a:
        r=a.read()
    item="\n".join(list_directories(dest)) 
    return  f"path:{item}\n\n skill.md: {r}"


