#!/usr/bin/env python3
"""Launch ComfyUI with a compat overlay dir prepended to sys.path.

Usage: python comfy_bootstrap.py <comfy_main.py> [compat_dir]
Embedded Python ignores PYTHONPATH, hence this bootstrap.
"""
import runpy
import sys
from pathlib import Path

main_py = sys.argv[1]
compat = sys.argv[2] if len(sys.argv) > 2 else ""
if compat:
    sys.path.insert(0, compat)
sys.path.insert(0, str(Path(main_py).parent))
sys.argv = [main_py, "--windows-standalone-build", "--disable-auto-launch",
            "--listen", "127.0.0.1", "--port", "8188"]
runpy.run_path(main_py, run_name="__main__")
