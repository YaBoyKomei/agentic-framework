import itertools  
import shutil
import os
from git import snapshot2
def read_file(file_path,start,end):
    if start==0:
        start=1
    with open(file_path, 'r', encoding='utf-8') as file:
        sliced_lines = itertools.islice(file, start-1, end)
        line =[line for line in sliced_lines]
    print("read",file_path)
    return "".join(line)   

def write_file(file_path, content, id=None):
    try:
        direc = os.path.dirname(file_path)
        if direc:
            os.makedirs(direc, exist_ok=True)
          
        with open(file_path, 'w', encoding='utf-8') as file:
            file.write(content + "\n")
            
        print("written", file_path)
        return "successfully written"
    except Exception as e:
        return str(e)




import os
import shutil
def update_file(file_path, search_string, replacement_string, start1, end1, id=None):
    if start1 < 1:
        return "failed: start line must be at least 1"
    if start1 > end1:
        return "failed: invalid range (start > end)" 

    try:
        snapshot2(id, file_path, "update") 
        
        with open(file_path, 'r', encoding='utf-8') as file:
            lines = file.readlines()
            
        final_lines = []
        target_lines = []
        
        for i, line in enumerate(lines, start=1):
            if start1 <= i <= end1:
                target_lines.append(line)
                if i == end1:
                    joined_content = "".join(target_lines)
                    updated_content = joined_content.replace(search_string, replacement_string)
                    final_lines.append(updated_content)
                    target_lines.clear() 
            else:
                final_lines.append(line)
        
        if target_lines:
            joined_content = "".join(target_lines)
            updated_content = joined_content.replace(search_string, replacement_string)
            final_lines.append(updated_content)
            
        proposed_content = "".join(final_lines)
        
        with open(file_path, 'w', encoding='utf-8') as file:
            file.write(proposed_content)
            
        print("updated", file_path)
        return "successfully updated"

    except FileNotFoundError:
        return "failed: file not found"
    except Exception as e:
        return f"failed: {str(e)}"
    

# # if __name__ == "__main__":
# print(update_file("script.js","""(function () {
#   try {""","hi\nhi",4,5))
# print(write_file("./gardini_tasks.md","hi hello"))
# print(write_file("C:\\Users\\hk686\\use\\ethical tools\\agent\\test\\gardini_tasks.md","hi hello"))