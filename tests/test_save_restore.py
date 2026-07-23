"""
Integration test: verify bookmark & reading position save/restore cycle.
"""
import os
import sys
import shutil
import tempfile
import tkinter as tk
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def create_test_file():
    tmpdir = tempfile.mkdtemp()
    test_file = Path(tmpdir) / "test_book.txt"
    parts = []
    for i in range(1, 50):
        title = f"第{i}章 测试章节"
        body = f"这是第{i}章的正文内容。" * 30
        parts.append(title + "\n\n" + body + "\n\n")
    test_file.write_text("".join(parts), encoding="utf-8")
    return str(test_file), tmpdir


def test_save_restore_cycle():
    db_path = Path.home() / ".nova-reader" / "nova.db"
    if db_path.exists():
        db_path.unlink()
    import src.database.manager as dbm
    dbm._db_manager = None

    file_path, tmpdir = create_test_file()
    errors = []

    try:
        from src.ui.main_window import MainWindow

        # ─── Session 1: open, scroll, add bookmarks, close ───
        root1 = tk.Tk()
        root1.withdraw()
        win1 = MainWindow(root1)
        win1._open_file(file_path)
        root1.update()

        book = win1._current_book
        content = book.get_full_text()
        total_chars = len(content)

        scroll_positions = [
            total_chars // 4,
            total_chars // 2,
            total_chars * 3 // 4,
        ]

        for target_pos in scroll_positions:
            target_pos = max(0, min(target_pos, total_chars - 1))
            win1._reader_view.configure(state=tk.NORMAL)
            win1._reader_view.see(f"1.0 + {target_pos} chars")
            win1._reader_view.configure(state=tk.DISABLED)
            root1.update()
            root1.update_idletasks()

            saved_path = win1.current_file_path
            win1.current_file_path = file_path
            try:
                win1._on_add_bookmark()
            finally:
                win1.current_file_path = saved_path

        # Verify bookmarks in DB
        book_record = win1.db.get_book(file_path)
        if not book_record:
            errors.append("[Session1] get_book returned None after adding bookmarks")
        else:
            bms = win1.db.get_bookmarks(book_record.id)
            if len(bms) != 3:
                errors.append(f"[Session1] DB bookmarks: expected 3, got {len(bms)}")

        # Verify bookmarks in memory
        if len(win1.reading.bookmarks) != 3:
            errors.append(f"[Session1] reading.bookmarks: expected 3, got {len(win1.reading.bookmarks)}")

        # Save reading position (on_close)
        visible_index = win1._reader_view.index("@0,0")
        visible_chars = win1._reader_view.get("1.0", visible_index)
        visible_char_offset = len(visible_chars)
        ch = book.find_chapter_by_position(visible_char_offset)
        if ch < 0:
            ch = 0
        scroll_offset = max(0, visible_char_offset - book.chapters[ch].start_pos)
        win1.db.save_reading_position(file_path, scroll_offset, ch)
        root1.destroy()

        # ─── Session 2: reopen ───
        dbm._db_manager = None
        root2 = tk.Tk()
        root2.withdraw()
        win2 = MainWindow(root2)
        win2._open_file(file_path)
        root2.update()

        # Check reading position in DB
        pos = win2.db.get_reading_position(file_path)
        if pos["chapter"] != ch:
            errors.append(f"[Session2] DB ch: {pos['chapter']} != {ch}")
        if pos["position"] != scroll_offset:
            errors.append(f"[Session2] DB pos: {pos['position']} != {scroll_offset}")

        # Check actual restored position in text widget
        visible_index2 = win2._reader_view.index("@0,0")
        visible_chars2 = win2._reader_view.get("1.0", visible_index2)
        actual_offset = len(visible_chars2)
        actual_ch = book.find_chapter_by_position(actual_offset)
        if actual_ch < 0:
            actual_ch = 0
        actual_scroll = max(0, actual_offset - book.chapters[actual_ch].start_pos)

        if actual_ch != ch:
            errors.append(f"[Session2] Restored ch: {actual_ch} != {ch}")
        if abs(actual_scroll - scroll_offset) > 120:
            errors.append(f"[Session2] Restored offset: {actual_scroll} != {scroll_offset} (diff={abs(actual_scroll-scroll_offset)})")

        # Check bookmarks in reading.bookmarks
        if len(win2.reading.bookmarks) != 3:
            errors.append(f"[Session2] reading.bookmarks: expected 3, got {len(win2.reading.bookmarks)}")

        # Check bookmarks in DB
        book_record = win2.db.get_book(file_path)
        if not book_record:
            errors.append("[Session2] get_book returned None")
        else:
            bms = win2.db.get_bookmarks(book_record.id)
            if len(bms) != 3:
                errors.append(f"[Session2] DB bookmarks: expected 3, got {len(bms)}")

        root2.destroy()

    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)

    return errors


if __name__ == "__main__":
    errors = test_save_restore_cycle()
    if errors:
        print("\n✗ FAILURES:")
        for e in errors:
            print(f"  - {e}")
        sys.exit(1)
    else:
        print("\n✓ ALL TESTS PASSED")
        print("  - Reading position saved & restored correctly")
        print("  - 3 bookmarks persisted & restored in DB")
        print("  - 3 bookmarks restored to reading.bookmarks")
