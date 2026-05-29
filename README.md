# Omni Agent Framework

Welcome to the **Omni Agent Framework** — a highly autonomous, extensible, and state-aware AI agent ecosystem designed for robust execution of complex coding, terminal management, and system administration tasks.

## 🚀 Key Features

### 1. Advanced Terminal Management (`trm.py`)
- **Persistent Shells:** Spawns asynchronous PowerShell instances to execute background servers and long-running processes without blocking the main agent loop.
- **Safety First:** Includes an interactive user-confirmation flow for all destructive or modifying terminal commands, with an optional `--sup` bypass flag for full autonomy.
- **State Parsing:** Intelligently captures terminal output, command statuses, and interactive prompt requests.

### 2. Version Control & Snapshot Reverting (`git.py`)
- **Git-like State Tracking:** Automatically captures the complete directory tree structure and individual file states before executing any prompt.
- **Instant Rollback:** Includes a `/revert` command allowing users to seamlessly roll back to a prior state. It safely restores modified files and completely removes newly generated garbage files.
- **Diff-less Operations:** Directly reads, updates, and writes files seamlessly without cumbersome IDE conflict markers.

### 3. Dynamic Skill System (`skill_loader.py`)
- **Pluggable Architecture:** Load specialized skills and tools dynamically into the agent's workspace.
- **Context Isolation:** Safely copies required skill scripts and context documents into the working environment.

### 4. Multi-Model Support
- Seamlessly interfaces with top-tier LLMs via dedicated integration scripts, including **Qwen**, **GPT-4** (`github.py`), **Gemini** (`gemini.py`), **Claude** (`claude.py`), and **DeepSeek**.

### 5. Multi-Agent Workflows (`attention.py`)
- Supports delegating complex or repetitive sub-tasks to dedicated worker processes.
- Maintains separate session histories to prevent context window bloat and duplicate logs.

### 6. Built-in Web & System Utilities
- **Web Browsing:** Integrated `web.py` to securely fetch documentation, search the web via APIs, and read online resources.
- **File Parsing:** `read.py` and `grep.py` provide deep system insights and search functionalities.

## 🛠️ Installation & Setup

1. **Clone the repository.**
2. **Install requirements:**
   ```bash
   pip install -r requirements.txt
   ```
3. **Configure Environment:**
   Create a `.env` file in the root directory and add your required API keys (e.g., `GITHUB_TOKEN`, `GEMINI_API_KEY`, etc.). Make sure `.env` is added to your `.gitignore`.

## 🎮 Usage

Run the primary agent driver script:

```bash
python ai.py
```

### Full Autonomy Mode
To grant the agent full terminal execution privileges without needing to type `y/n` for every command, use the bypass flag:

```bash
python ai.py --sup
```

### Reverting State
If the agent makes a mistake or you want to undo a feature, type `/revert` in the prompt. A menu will appear allowing you to select a previous state to instantly roll back the entire directory tree and file contents.

## 📂 Project Structure

- `ai.py` - The main conversational loop and orchestrator.
- `attention.py` - Worker agent logic for sub-tasks.
- `trm.py` - Terminal and shell session manager.
- `git.py` - Snapshot recording, tree tracking, and state reverting.
- `read.py` / `web.py` - Utility modules for IO and web interaction.
- `skills/` - Directory for pluggable agent skills.

---
*Built with ❤️ for advanced, agentic AI workflows.*

**Developed by: yaboy komei**
