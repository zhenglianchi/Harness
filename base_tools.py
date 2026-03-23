import subprocess
from config import WORKDIR


def safe_path(p : str):
    path = (WORKDIR / p).resolve()
    if not path.is_relative_to(WORKDIR):
        raise ValueError(f"Invalid path: {p}")
    return path

def run_bash(command: str):
    dangerous = ["rm -rf /", "sudo", "shutdown", "reboot", "> /dev/"]
    if any(cmd in command for cmd in dangerous):
        return "Dangerous command detected, not running"
    try:
        r = subprocess.run(command, shell=True, check=True, capture_output=True, text=True, timeout=10)
        out = (r.stdout + r.stderr).strip()
        return out[5000:] if out else f"the {command} (no output)"
    except subprocess.TimeoutExpired:
        return f"the {command} (timeout)"
    
def run_read(path: str, limit: int = None):
    try:
        lines = safe_path(path).read_text(encoding="utf-8").splitlines()
        if limit and limit < len(lines):
            lines = lines[:limit] + [f"... truncated {len(lines) - limit} lines"]
        return "\n".join(lines)
    except Exception as e:
        return f"Error reading file: {e}"
    
def run_write(path: str, content: str):
    try:
        fp = safe_path(path)
        fp.parent.mkdir(parents=True, exist_ok=True)
        fp.write_text(content, encoding="utf-8")
        return f"Wrote {len(content)} bytes to {path}"
    except Exception as e:
        return f"Error: {e}"

def run_edit(path: str, old_text: str, new_text: str):
    try:
        fp = safe_path(path)
        c = fp.read_text(encoding="utf-8")
        if old_text not in c:
            return f"Error: Text not found in {path}"
        fp.write_text(c.replace(old_text, new_text, 1), encoding="utf-8")
        return f"Edited {path}"
    except Exception as e:
        return f"Error: {e}"