#!/usr/bin/env python3
"""
Nova Reader - CLI entry point
"""
import sys
import os
import argparse
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))


def cmd_open(args):
    from src.file_parser.registry import parse_file
    from src.encoding.detection import detect_encoding
    path = Path(args.file)
    if not path.exists():
        print(f"Error: File not found: {args.file}")
        return 1
    result = detect_encoding(str(path))
    print(f"Detected encoding: {result.encoding} (confidence: {result.confidence:.1%}, method: {result.detected_by})")
    book = parse_file(path)
    print(f"Title: {book.metadata.title}")
    print(f"Author: {book.metadata.author}")
    print(f"Format: {book.metadata.file_format}")
    print(f"Size: {book.metadata.file_size} bytes")
    print(f"Chapters: {book.metadata.chapter_count}")
    print(f"Words: {book.metadata.word_count}")
    print(f"Errors: {len(book.errors)}")
    print(f"Warnings: {len(book.warnings)}")
    for w in book.warnings:
        print(f"  [WARN] {w}")
    for e in book.errors:
        print(f"  [ERROR] {e}")
    if args.dump:
        for i, ch in enumerate(book.chapters[:5]):
            print(f"\n--- Chapter {i+1}: {ch.title} ---")
            preview = ch.content[:200].replace('\n', '\\n')
            print(preview + "..." if len(ch.content) > 200 else preview)
    return 0


def cmd_gui(args):
    from src.main.controller import Application
    app = Application()
    return app.run()


def cmd_info(args):
    from src.file_parser.registry import ParserRegistry
    from src.encoding.detection import detect_encoding, is_binary_file
    info = {
        "path": args.file,
        "exists": Path(args.file).exists(),
        "is_binary": is_binary_file(args.file) if Path(args.file).exists() else False,
    }
    if Path(args.file).exists():
        reg = ParserRegistry()
        info["format"] = reg.detect_format(Path(args.file))
        if not info["is_binary"]:
            result = detect_encoding(args.file)
            info["encoding"] = result.encoding
            info["encoding_confidence"] = result.confidence
    for k, v in info.items():
        print(f"{k}: {v}")
    return 0


def main():
    parser = argparse.ArgumentParser(description="Nova Reader")
    subparsers = parser.add_subparsers(dest="command", help="Commands")

    p_open = subparsers.add_parser("open", help="Open a file")
    p_open.add_argument("file", help="File path")
    p_open.add_argument("--dump", action="store_true", help="Dump chapter content")

    subparsers.add_parser("gui", help="Launch GUI")

    p_info = subparsers.add_parser("info", help="Show file info")
    p_info.add_argument("file", help="File path")

    args = parser.parse_args()

    if args.command == "open":
        return cmd_open(args)
    elif args.command == "gui":
        return cmd_gui(args)
    elif args.command == "info":
        return cmd_info(args)
    else:
        parser.print_help()
        return 0


if __name__ == "__main__":
    sys.exit(main())
