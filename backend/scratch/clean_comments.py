import os
import re

def remove_python_comments(content):
    # Remove multi-line comments
    content = re.sub(r'\"\"\"[\s\S]*?\"\"\"', '', content)
    content = re.sub(r'\'\'\'[\s\S]*?\'\'\'', '', content)
    # Remove single-line comments (ignoring those inside strings)
    lines = content.split('\n')
    new_lines = []
    for line in lines:
        if '#' in line:
            # Simple check for # not inside a string (not perfect but covers most cases)
            parts = re.split(r'(\".*?\"|\'.*?\')', line)
            clean_line = ""
            for part in parts:
                if '#' in part and not (part.startswith('"') or part.startswith("'")):
                    clean_line += part.split('#')[0]
                    break
                else:
                    clean_line += part
            new_lines.append(clean_line.rstrip())
        else:
            new_lines.append(line.rstrip())
    return '\n'.join(new_lines)

def remove_js_comments(content):
    # Remove multi-line comments
    content = re.sub(r'/\*[\s\S]*?\*/', '', content)
    # Remove single-line comments
    lines = content.split('\n')
    new_lines = []
    for line in lines:
        if '//' in line:
            parts = re.split(r'(\".*?\"|\'.*?\')', line)
            clean_line = ""
            for part in parts:
                if '//' in part and not (part.startswith('"') or part.startswith("'")):
                    clean_line += part.split('//')[0]
                    break
                else:
                    clean_line += part
            new_lines.append(clean_line.rstrip())
        else:
            new_lines.append(line.rstrip())
    return '\n'.join(new_lines)

files_to_clean = [
    'backend/app.py',
    'backend/config.py',
    'backend/data_manager.py',
    'backend/main.py',
    'backend/predictor.py',
    'backend/scanner.py',
    'backend/trade_executor.py',
    'frontend/app.js'
]

root_dir = '/Users/kunalsmacbookpro/Desktop/Tradology-AI'

for rel_path in files_to_clean:
    full_path = os.path.join(root_dir, rel_path)
    if os.path.exists(full_path):
        with open(full_path, 'r') as f:
            content = f.read()
        
        if rel_path.endswith('.py'):
            cleaned = remove_python_comments(content)
        elif rel_path.endswith('.js'):
            cleaned = remove_js_comments(content)
        else:
            continue
            
        # Remove multiple consecutive blank lines
        cleaned = re.sub(r'\n\s*\n\s*\n', '\n\n', cleaned)
        
        with open(full_path, 'w') as f:
            f.write(cleaned)
        print(f"Cleaned {rel_path}")
