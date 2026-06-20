# tools.py - functions that agent can call
import subprocess
import datetime

def read_file(path):
    with open(path, 'r') as f:
        return f.read()

def write_file(path, content):
    with open(path, 'w') as f:
        f.write(content)
    return f"Written to {path}"

def run_command(cmd):
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    return result.stdout

def get_time():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

TOOLS = {
    "read_file": read_file,
    "write_file": write_file, 
    "run_command": run_command,
    "get_time": get_time
}

TOOL_DESCRIPTIONS = """
Available tools:
- read_file(path) - read content from file
- write_file(path, content) - save content to file
- run_command(cmd) - execute terminal command
- get_time() - get current time
"""