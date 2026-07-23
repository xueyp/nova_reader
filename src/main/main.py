#!/usr/bin/env python3
"""
Nova Reader - Main Entry Point

Usage:
    python3 src/main/main.py              -> Launch GUI
    python3 src/main/main.py open <file>  -> Open & parse a file
    python3 src/main/main.py info <file>  -> Show file metadata
"""

import sys
import os

_src_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_proj_dir = os.path.dirname(_src_dir)
if _proj_dir not in sys.path:
    sys.path.insert(0, _proj_dir)


def main():
    from src.cli.main import main as cli_main
    return cli_main()


if __name__ == "__main__":
    sys.exit(main())
