import os
import re

def search_files(directory, search_term, use_regex=False):
    results = []
    ignore_dirs = {'.git', '__pycache__', 'node_modules', 'venv', '.env', 'ai_workspace'}
    if use_regex:
        try:
            pattern = re.compile(search_term)
        except re.error as e:
            return f"Invalid regex pattern: {e}"

    for root, dirs, files in os.walk(directory):
        # Modify the 'dirs' list in-place to skip ignored folders entirely
        dirs[:] = [d for d in dirs if d not in ignore_dirs and not d.startswith('.')]

        for file in files:
            file_path = os.path.join(root, file)
            
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    for line_num, line in enumerate(f, start=1):
                        match = False
                        if use_regex:
                            if pattern.search(line):
                                match = True
                        else:
                            if search_term in line:
                                match = True
                                
                        if match:
                            clean_line = line.strip()
                            results.append(f"{file_path}:{line_num}: {clean_line}")
                            if len(results) >= 100:
                                results.append("... [Results truncated. Too many matches. Please refine your search.]")
                                return "\n".join(results)
                                
            except (UnicodeDecodeError, PermissionError):
                pass
                
    if not results:
        return f"No matches found for '{search_term}'."
        
    return "\n".join(results)
# print(search_files("C:\\Users\\hk686\\use\\ethical tools\\agent","gemini"))