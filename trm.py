import os
import shlex
import subprocess
import threading
import time
import queue
import uuid
from git import snapshot2

class AgentTerminal:
    def __init__(self):
        self.delimiter = f"__PROMPT_{uuid.uuid4().hex[:8]}__"
        self.history = ""
        env = os.environ.copy()
        env["PYTHONIOENCODING"] = "utf-8"
        self.process = subprocess.Popen(
            ["powershell", "-NoProfile", "-NoLogo"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, 
            text=True,
            encoding="utf-8",
            errors="replace",
            bufsize=1,
            env=env
        )
        self.output_queue = queue.Queue()
        self.reader_thread = threading.Thread(target=self._read_stdout, daemon=True)
        self.reader_thread.start()
        # Redefine the PowerShell prompt to be our unique delimiter
        # This completely eliminates prompt parsing issues and gives us a clean boundary
        self.process.stdin.write(f"function prompt {{ '{self.delimiter}' }}\n")
        self.process.stdin.flush()
        # Wait for the first custom prompt to appear, draining the startup banner
        self._drain_startup_banner()

    def _read_stdout(self):
        while True:
            try:
                char = self.process.stdout.read(1)
                if not char:
                    break
                self.output_queue.put(char)
            except ValueError:
                break

    def _drain_startup_banner(self):
        output = ""
        start = time.time()
        while time.time() - start < 10:
            if not self.output_queue.empty():
                output += self.output_queue.get()
                if self.delimiter in output:
                    break
            else:
                time.sleep(0.05)
        # One tiny sleep to ensure we don't grab trailing newlines from the prompt if any
        time.sleep(0.1)
        while not self.output_queue.empty():
            self.output_queue.get()

    def validate_safe_command(self,command: str):
        try:
            # posix=False ensures Windows backslashes aren't treated as escape characters
            args = shlex.split(command, posix=False)
        except ValueError:
            # Failsafe for syntax errors like unmatched quotes
            return None

        if not args:
            return None

        cmd_base = args[0].lower()
        delete_cmds = {'remove-item', 'rm', 'del', 'rmdir', 'rd', 'erase'}

        if cmd_base in delete_cmds:
            extracted_path = "Unknown Path"
            
            # Iterate through arguments to find the target path
            for i in range(1, len(args)):
                arg = args[i]
                
                # 1. Check for explicit PowerShell Path flags
                if arg.lower() in ['-path', '-literalpath']:
                    if i + 1 < len(args):
                        extracted_path = args[i+1]
                    break
                    
                # 2. Ignore other flags/switches (starts with '-' or '/')
                elif arg.startswith('-') or arg.startswith('/'):
                    continue
                    
                # 3. The first positional argument is treated as the target path
                else:
                    extracted_path = arg
                    break
            
            # Clean up any surrounding quotes tokenized by shlex
            clean_path = extracted_path.strip("\"'")
            
            return clean_path
        return None
    def run_command(self, command, timeout=60,id=None):
        path=self.validate_safe_command(command)
        if path:
            snapshot2(id, path, "delete")
            print(f"[SYSTEM ALERT: Detected potential delete command targeting '{path}'.]")
        while not self.output_queue.empty():
            self.output_queue.get()

        self.process.stdin.write(command + "\n")
        self.process.stdin.flush()
        
        return self._wait_for_output(command, timeout)

    def send_input(self, text, wait_sec=1):
        self.process.stdin.write(text + "\n")
        self.process.stdin.flush()
        time.sleep(wait_sec)
        
        output = ""
        while not self.output_queue.empty():
            output += self.output_queue.get()
        
        clean_output = output.strip()
        if clean_output:
            self.history += clean_output + "\n"
        return clean_output

    def _wait_for_output(self, command, timeout):
        output = ""
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            if not self.output_queue.empty():
                output += self.output_queue.get()
                  
                if self.delimiter in output:
                    clean_output = output.replace(self.delimiter, "")
                    clean_output = clean_output.strip()
                    if clean_output.startswith(command):
                        clean_output = clean_output[len(command):].strip()
                    
                    print(clean_output)
                    final_output = self._check_for_prompts(clean_output)
                    self.history += final_output + "\n"
                    return final_output
            else:
                time.sleep(0.05)
                
        final_output = self._check_for_prompts(output.strip() + f"\n\n[SYSTEM ALERT: Command timed out after {timeout} seconds. If this is a server, it is still running.]")
        self.history += final_output + "\n"
        return final_output

    def _check_for_prompts(self, clean_output):
        prompt_indicators = ["(y/n)", "[y/n]", "?", "confirm"]
        if any(indicator in clean_output.lower()[-100:] for indicator in prompt_indicators):
            clean_output += "\n\n[SYSTEM ALERT: The terminal appears to be suspended, waiting for input. Use 'send_input' to reply.]"
        return clean_output

    def check_status(self):
        """Reads all pending output in the queue and returns the full terminal history."""
        output = ""
        # A tiny sleep ensures we catch immediate errors if called right after a timeout
        time.sleep(0.1) 
        
        while not self.output_queue.empty():
            output += self.output_queue.get()
            
        if self.delimiter in output:
            output = output.replace(self.delimiter, "").strip() 
            
        clean_output = output.strip()
        if clean_output:
            self.history += clean_output + "\n"
            
        if not self.history.strip():
            return "[No output history yet. The process is either idle or running smoothly.]"  
            
        return self.history.strip()
    
    def close(self):
        if self.process.poll() is None:
            self.process.terminate()

class TerminalManager:
    """Manages multiple terminal instances for the agent."""
    def __init__(self):
        self.terminals = {}

    def _get_terminal(self, terminal_id):
        # Automatically create a new terminal if the ID doesn't exist yet
        if terminal_id not in self.terminals:
            self.terminals[terminal_id] = AgentTerminal()
        return self.terminals[terminal_id]

    def run_command(self, command, terminal_id="a", timeout=10,id=None):
        import sys
        if "--sup" not in sys.argv:
            choice = input(f"\n[Terminal {terminal_id}] The agent wants to run: {command}\nExecute? [y/n]: ").strip().lower()
            if choice != 'y':
                return "[SYSTEM ALERT: Command execution cancelled by user.]"
                
        print(f"[Terminal {terminal_id}] Running: {command}") # Helpful for your own debugging
        term = self._get_terminal(terminal_id)
        return term.run_command(command, timeout,id)

    def send_input(self, text, terminal_id="a", wait_sec=1):
        import sys
        if "--sup" not in sys.argv:
            choice = input(f"\n[Terminal {terminal_id}] The agent wants to send input: {text}\nSend? [y/n]: ").strip().lower()
            if choice != 'y':
                return "[SYSTEM ALERT: Input cancelled by user.]"
                
        print(f"[Terminal {terminal_id}] Sending Input: {text}")
        term = self._get_terminal(terminal_id)
        return term.send_input(text, wait_sec)

    def check_status(self, terminal_id="a"):
        print(f"[Terminal {terminal_id}] Checking status/logs...")
        if terminal_id not in self.terminals:
            return f"[SYSTEM ALERT: Terminal '{terminal_id}' does not exist.]"
        return self.terminals[terminal_id].check_status()
      
    def close_all(self):
        for term in self.terminals.values():
            term.close()


manager = TerminalManager()

