"""
Test reading position save/restore full cycle.
"""
import os
import sys
import shutil
import tempfile
import tkinter as tk
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from database.manager import get_database
from file_parser.registry import parse_file


def simulate_on_close(reader, book, db, file_path):
    """Simulate on_close: compute position and save to DB."""
    visible_index = reader.index("@0,0")
    visible_chars = reader.get("1.0", visible_index)
    visible_char_offset = len(visible_chars)
    ch = book.find_chapter_by_position(visible_char_offset)
    if ch < 0:
        ch = 0
    scroll_offset = max(0, visible_char_offset - book.chapters[ch].start_pos)
    db.save_reading_position(str(file_path), scroll_offset, ch)
    return ch, scroll_offset, visible_char_offset


def simulate_open_file(reader, book, db, file_path):
    """Simulate _open_file: delete old content, insert new, restore position."""
    reader.configure(state=tk.NORMAL)
    reader.delete("1.0", tk.END)
    reader.insert("1.0", book.get_full_text())
    reader.configure(state=tk.DISABLED)
    reader.configure(font=("SimSun", 14))

    pos = db.get_reading_position(str(file_path))
    ch = pos["chapter"]
    scroll_offset = pos["position"]
    if ch > 0 or scroll_offset > 0:
        if ch < len(book.chapters):
            target = book.chapters[ch].start_pos + scroll_offset
            reader.configure(state=tk.NORMAL)
            reader.see(f"1.0 + {target} chars")
            reader.configure(state=tk.DISABLED)

    visible_index = reader.index("@0,0")
    visible_chars = reader.get("1.0", visible_index)
    actual_offset = len(visible_chars)
    actual_ch = book.find_chapter_by_position(actual_offset)
    if actual_ch < 0:
        actual_ch = 0
    actual_scroll = max(0, actual_offset - book.chapters[actual_ch].start_pos)
    return actual_ch, actual_scroll, actual_offset


def test_full_cycle():
    """Full cycle: open -> scroll -> close -> reopen -> verify."""
    db_path = Path.home() / ".nova-reader" / "reading_data.db"
    if db_path.exists():
        db_path.unlink()

    tmpdir = tempfile.mkdtemp()
    test_file = Path(tmpdir) / "test_book.txt"
    content_parts = []
    for i in range(1, 6):
        chapter_title = f"第{i}章 测试章节标题"
        chapter_body = f"这是第{i}章的内容。" * 100 + f"\n【第{i}章独有标记】" + "\n"
        content_parts.append(chapter_title + "\n\n" + chapter_body)
    full_text = "".join(content_parts)
    test_file.write_text(full_text, encoding="utf-8")

    try:
        book = parse_file(test_file)
        db = get_database()

        test_offsets = [
            0,
            len(full_text) // 10,
            len(full_text) // 4,
            len(full_text) // 2,
            len(full_text) * 3 // 4,
            len(full_text) - 100,
        ]

        passed = 0
        failed = 0

        for target_pos in test_offsets:
            target_pos = min(target_pos, len(full_text) - 1)

            # Session 1: open, scroll to target, close (save)
            root = tk.Tk()
            root.withdraw()
            reader = tk.Text(root, wrap=tk.WORD, width=80, height=25, font=("SimSun", 14))
            reader.insert("1.0", book.get_full_text())
            root.update()

            reader.configure(state=tk.NORMAL)
            reader.see(f"1.0 + {target_pos} chars")
            reader.configure(state=tk.DISABLED)
            root.update()

            saved_ch, saved_offset, saved_visible = simulate_on_close(reader, book, db, test_file)
            root.destroy()

            # Session 2: reopen, restore position
            root = tk.Tk()
            root.withdraw()
            reader = tk.Text(root, wrap=tk.WORD, width=80, height=25, font=("SimSun", 14))
            actual_ch, actual_scroll, actual_visible = simulate_open_file(reader, book, db, test_file)

            print(f"\n  Target pos: {target_pos}")
            print(f"    Saved:    ch={saved_ch}, offset={saved_offset}, visible_chars={saved_visible}")
            print(f"    Restored: ch={actual_ch}, offset={actual_scroll}, visible_chars={actual_visible}")

            tolerance = 120  # ~1-2 lines in typical font
            if actual_ch == saved_ch and abs(actual_scroll - saved_offset) < tolerance:
                print(f"    \u2713 MATCH")
                passed += 1
            else:
                print(f"    \u2717 MISMATCH (ch_diff={actual_ch - saved_ch}, offset_diff={abs(actual_scroll - saved_offset)})")
                failed += 1

            root.destroy()

        print(f"\n  Results: {passed}/{passed + failed} passed")
        assert failed == 0, f"{failed} test(s) failed"

    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


if __name__ == "__main__":
    print("=== Full Cycle Test ===")
    test_full_cycle()
    print("\n\u2713 All tests passed")
