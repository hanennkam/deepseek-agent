import os
import json
import subprocess
import re
import shutil
from datetime import datetime
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com"
)

# ========== HELPER FUNCTIONS ==========
def parse_range(text):
    """Convert '2021 to 2026' into ['2021','2022','2023','2024','2025','2026']"""
    match = re.search(r'(\d{4})\s*(?:to|-)\s*(\d{4})', text)
    if match:
        start = int(match.group(1))
        end = int(match.group(2))
        return [str(year) for year in range(start, end + 1)]
    
    match = re.search(r'from\s+(\d{4})\s+to\s+(\d{4})', text, re.IGNORECASE)
    if match:
        start = int(match.group(1))
        end = int(match.group(2))
        return [str(year) for year in range(start, end + 1)]
    
    matches = re.findall(r'\b(\d{4})\b', text)
    if len(matches) > 1:
        return matches
    
    return None

# ========== FOLDER TOOLS ==========
def create_folder(path: str):
    """Create a single folder"""
    try:
        os.makedirs(path, exist_ok=True)
        return f"✅ Created: {path}"
    except Exception as e:
        return f"❌ Failed: {path} - {str(e)}"

def create_multiple_folders(paths: list):
    """Create multiple folders at once"""
    results = []
    for path in paths:
        try:
            os.makedirs(path, exist_ok=True)
            results.append(f"✅ Created: {path}")
        except Exception as e:
            results.append(f"❌ Failed: {path} - {str(e)}")
    return "\n".join(results)

def create_years_range(start_year: int, end_year: int, parent_folder: str = ""):
    """Create folders for a range of years"""
    years = range(start_year, end_year + 1)
    results = []
    for year in years:
        folder_path = os.path.join(parent_folder, str(year)) if parent_folder else str(year)
        os.makedirs(folder_path, exist_ok=True)
        results.append(f"✅ Created: {folder_path}")
    return "\n".join(results)

# ========== FILE ORGANIZATION TOOLS ==========
def list_files(directory: str = "."):
    """List all files in directory"""
    try:
        files = [f for f in os.listdir(directory) if os.path.isfile(os.path.join(directory, f))]
        return f"Files in '{directory}':\n" + "\n".join(files) if files else "No files found"
    except Exception as e:
        return f"Error: {str(e)}"

def organize_by_type(directory: str = "."):
    """Organize files into folders based on extension"""
    file_types = {
        'Images': ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.svg', '.webp'],
        'Documents': ['.pdf', '.doc', '.docx', '.txt', '.md', '.rtf', '.odt'],
        'Spreadsheets': ['.xls', '.xlsx', '.csv', '.numbers'],
        'Presentations': ['.ppt', '.pptx', '.key'],
        'Videos': ['.mp4', '.mov', '.avi', '.mkv', '.wmv', '.flv', '.webm'],
        'Audio': ['.mp3', '.wav', '.flac', '.aac', '.ogg', '.m4a'],
        'Archives': ['.zip', '.rar', '.7z', '.tar', '.gz'],
        'Code': ['.py', '.js', '.html', '.css', '.cpp', '.java', '.go', '.rs', '.php'],
        'Executables': ['.exe', '.msi', '.app', '.deb', '.rpm'],
        'Fonts': ['.ttf', '.otf', '.woff', '.woff2'],
    }
    
    moved = []
    for filename in os.listdir(directory):
        filepath = os.path.join(directory, filename)
        if os.path.isfile(filepath):
            ext = os.path.splitext(filename)[1].lower()
            folder_name = 'Others'
            for category, extensions in file_types.items():
                if ext in extensions:
                    folder_name = category
                    break
            
            folder_path = os.path.join(directory, folder_name)
            os.makedirs(folder_path, exist_ok=True)
            
            new_path = os.path.join(folder_path, filename)
            os.rename(filepath, new_path)
            moved.append(f"{filename} → {folder_name}/")
    
    return f"✅ Organized {len(moved)} files:\n" + "\n".join(moved[:20]) + (f"\n... and {len(moved)-20} more" if len(moved) > 20 else "")

def organize_by_date(directory: str = "."):
    """Organize files by modification date (year/month)"""
    moved = []
    for filename in os.listdir(directory):
        filepath = os.path.join(directory, filename)
        if os.path.isfile(filepath):
            mod_time = os.path.getmtime(filepath)
            year = datetime.fromtimestamp(mod_time).strftime("%Y")
            month = datetime.fromtimestamp(mod_time).strftime("%m-%B")
            
            folder_path = os.path.join(directory, year, month)
            os.makedirs(folder_path, exist_ok=True)
            
            new_path = os.path.join(folder_path, filename)
            os.rename(filepath, new_path)
            moved.append(f"{filename} → {year}/{month}/")
    
    return f"✅ Organized {len(moved)} files by date:\n" + "\n".join(moved[:20])

def delete_empty_folders(directory: str = "."):
    """Delete all empty folders in directory"""
    deleted = []
    for root, dirs, files in os.walk(directory, topdown=False):
        for dir_name in dirs:
            dir_path = os.path.join(root, dir_name)
            if not os.listdir(dir_path):
                os.rmdir(dir_path)
                deleted.append(dir_path)
    return f"✅ Deleted {len(deleted)} empty folders:\n" + "\n".join(deleted)

def create_backup(source: str, backup_name: str = None):
    """Create a backup of a folder"""
    if not backup_name:
        backup_name = f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    
    backup_path = os.path.join(os.path.dirname(source), backup_name)
    shutil.copytree(source, backup_path)
    return f"✅ Backup created: {backup_path}"

# ========== TOOLS SCHEMA ==========
TOOLS_SCHEMA = [
    {
        "type": "function",
        "function": {
            "name": "create_years_range",
            "description": "Create folders for a range of years. Use this when user says something like '2021 to 2026'",
            "parameters": {
                "type": "object",
                "properties": {
                    "start_year": {"type": "integer", "description": "Starting year"},
                    "end_year": {"type": "integer", "description": "Ending year"},
                    "parent_folder": {"type": "string", "description": "Optional parent folder name"}
                },
                "required": ["start_year", "end_year"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "create_multiple_folders",
            "description": "Create multiple folders at once from a list",
            "parameters": {
                "type": "object",
                "properties": {
                    "paths": {
                        "type": "array",
                        "items": {"type": "string"}
                    }
                },
                "required": ["paths"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "create_folder",
            "description": "Create a single folder",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string"}
                },
                "required": ["path"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "organize_by_type",
            "description": "Automatically organize files into folders by file type",
            "parameters": {
                "type": "object",
                "properties": {
                    "directory": {"type": "string", "description": "Directory to organize"}
                },
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "organize_by_date",
            "description": "Organize files by modification date into Year/Month folders",
            "parameters": {
                "type": "object",
                "properties": {
                    "directory": {"type": "string", "description": "Directory to organize"}
                },
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "list_files",
            "description": "List all files in a directory",
            "parameters": {
                "type": "object",
                "properties": {
                    "directory": {"type": "string", "description": "Directory to list"}
                },
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "delete_empty_folders",
            "description": "Delete all empty folders in a directory",
            "parameters": {
                "type": "object",
                "properties": {
                    "directory": {"type": "string", "description": "Directory to clean"}
                },
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "create_backup",
            "description": "Create a backup of a folder",
            "parameters": {
                "type": "object",
                "properties": {
                    "source": {"type": "string", "description": "Folder to backup"},
                    "backup_name": {"type": "string", "description": "Optional backup name"}
                },
                "required": ["source"]
            }
        }
    }
]

# ========== AGENT ==========
class PowerfulAgent:
    
    def __init__(self):
        self.messages = []
        
    def execute(self, task: str):
        self.messages.append({"role": "user", "content": task})
        
        # Check for year range FIRST
        year_range = parse_range(task)
        if year_range and len(year_range) > 1:
            result = create_multiple_folders(year_range)
            answer = f"I've created folders for years: {', '.join(year_range)}"
            self.messages.append({"role": "assistant", "content": answer})
            return f"{result}\n\n{answer}"
        
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=self.messages,
            tools=TOOLS_SCHEMA,
            tool_choice="auto"
        )
        
        message = response.choices[0].message
        
        if message.tool_calls:
            all_results = []
            for tool_call in message.tool_calls:
                tool_name = tool_call.function.name
                args = json.loads(tool_call.function.arguments)
                
                if tool_name == "create_years_range":
                    result = create_years_range(args["start_year"], args["end_year"], args.get("parent_folder", ""))
                elif tool_name == "create_multiple_folders":
                    result = create_multiple_folders(args["paths"])
                elif tool_name == "create_folder":
                    result = create_folder(args["path"])
                elif tool_name == "organize_by_type":
                    result = organize_by_type(args.get("directory", "."))
                elif tool_name == "organize_by_date":
                    result = organize_by_date(args.get("directory", "."))
                elif tool_name == "list_files":
                    result = list_files(args.get("directory", "."))
                elif tool_name == "delete_empty_folders":
                    result = delete_empty_folders(args.get("directory", "."))
                elif tool_name == "create_backup":
                    result = create_backup(args["source"], args.get("backup_name"))
                else:
                    result = f"Unknown tool: {tool_name}"
                
                all_results.append(result)
                
                self.messages.append({
                    "role": "assistant",
                    "content": None,
                    "tool_calls": [tool_call]
                })
                self.messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": result
                })
            
            combined_result = "\n\n".join(all_results)
            
            final_response = client.chat.completions.create(
                model="deepseek-chat",
                messages=self.messages
            )
            answer = final_response.choices[0].message.content
            self.messages.append({"role": "assistant", "content": answer})
            return f"{combined_result}\n\n{answer}"
        else:
            answer = message.content
            self.messages.append({"role": "assistant", "content": answer})
            return answer
    
    def run(self):
        print("=" * 60)
        print("🔥 DEEPSEEK POWER AGENT by Cikgu")
        print("=" * 60)
        print("✅ Create folders (understands '2021 to 2026')")
        print("✅ Organize files by type or date")
        print("✅ List files, delete empty folders, backup")
        print("=" * 60)
        
        while True:
            user_input = input("\n📝 You: ").strip()
            if user_input.lower() in ['exit', 'quit']:
                print("\n👋 Goodbye!")
                break
            if not user_input:
                continue
            
            print("\n🚀 Processing...")
            result = self.execute(user_input)
            print(f"\n🤖 Agent:\n{result}")

if __name__ == "__main__":
    agent = PowerfulAgent()
    agent.run()