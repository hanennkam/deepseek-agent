# DeepSeek AI Agent

A powerful Python AI agent powered by the DeepSeek API. This agent can understand natural language commands and perform file and folder management tasks.

## Features

- **Smart folder creation** — understands range expressions like "2021 to 2026" and creates all year folders
- **File organization** — organize files by type (images, documents, code, etc.) or by modification date
- **Backup & cleanup** — create folder backups and delete empty directories
- **Interactive CLI** — conversational interface with the DeepSeek API

## Requirements

- Python 3.11+
- DeepSeek API key

## Installation

```bash
# Clone the repo
git clone https://github.com/hanennkam/deepseek-agent.git
cd deepseek-agent

# Set up a virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

## Configuration

Copy `.env.example` to `.env` and add your DeepSeek API key:

```
DEEPSEEK_API_KEY=your_api_key_here
```

## Usage

```bash
python agent.py
```

The agent provides an interactive prompt where you can issue commands like:
- "Create folders 2021 to 2026"
- "Organize my Downloads folder by type"
- "List all files in Documents"
- "Backup the Projects folder"
- "Delete all empty folders here"

## License

MIT
