import os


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



# print(list_dir('gardini_project',max_depth=1))
