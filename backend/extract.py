import os
import re

def extract_code():
    guide_path = "../helping guides/Complete_RealLife_Implementation_Guide.md"
    with open(guide_path, "r", encoding="utf-8") as f:
        content = f.read()

    # The code blocks are introduced usually with the filename first, e.g. "### **FILE 1: config.py**"
    pattern = r"### \*\*FILE \d+: ([^* ]+)\*\*.*?\n```python\n(.*?)```"
    matches = re.finditer(pattern, content, re.DOTALL)
    
    found = False
    for match in matches:
        filename = match.group(1)
        code = match.group(2)
        print(f"Extracting {filename}...")
        with open(filename, "w", encoding="utf-8") as f:
            f.write(code.strip() + "\n")
        found = True

    if not found:
        print("No files extracted. Regex might be wrong.")

if __name__ == "__main__":
    extract_code()
