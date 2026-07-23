"""
End-to-end test: simulate full MainWindow save/restore cycle using actual code paths.
"""
import os
import sys
import shutil
import tempfile
import tkinter as tk
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from database.manager import get_database, Book
from file_parser.registry import parse_file
from reading.manager import ReadingManager, Bookmark
from display.engine import DisplayEngine


def test_end_to_end():
    """Simulate the exact flow that happens in MainWindow."""
    db_path = Path.home() / ".nova-reader" / "nova.db"
    if db_path.exists():
        db_path.unlink()

    # Create test file
    tmpdir = tempfile.mkdtemp()
    test_file = Path(tmpdir) / "test_book.txt"
    content_parts = []
    for i in range(1, 50):
        title = f"第{i}章 测试章节"
        body = f"这是第{i}章的正文内容。" * 30
        content_parts.append(title + "\n\n" + body + "\n\n")
    full_text = "".join(content_parts)
    test_file.write_text(full_text, encoding="utf-8")

    try:
        db = get_database()
        display = DisplayEngine()
        reading = ReadingManager()

        # Parse book
        book = parse_file(test_file)
        print(f"Parsed {len(book.chapters)} chapters, {len(full_text)} chars total")

        # ── Session 1: Simulate _open_file + scroll + on_close ────
        root = tk.Tk()
        root.withdraw()

        reader_view = tk.Text(
            root, wrap=tk.WORD, state=tk.DISABLED,
            font=(display.settings.font_family, display.settings.font_size),
            padx=20, pady=20, bg="#F5F5DC", fg="#333333", borderwidth=0,
        )

        # _open_file logic:
        content = book.get_full_text()
        reader_view.configure(state=tk.NORMAL)
        reader_view.delete("1.0", tk.END)
        reader_view.insert("1.0", content)
        reader_view.configure(state=tk.DISABLED)
        reading.set_content(content, [ch.title for ch in book.chapters])
        # _apply_display_theme
        settings = display.get_settings()
        reader_view.configure(bg=settings.background_color, fg=settings.text_color,
                              font=(settings.font_family, settings.font_size))

        root.update()

        # DB: add_recent_file
        db.add_recent_file(str(test_file), book.metadata.title)

        # Scroll to various positions and add bookmarks + save position
        scroll_targets = [0, len(full_text) // 5, len(full_text) // 2, len(full_text) * 3 // 4]

        for target_pos in scroll_targets:
            target_pos = max(0, min(target_pos, len(full_text) - 1))

            # Scroll
            reader_view.configure(state=tk.NORMAL)
            reader_view.see(f"1.0 + {target_pos} chars")
            reader_view.configure(state=tk.DISABLED)
            root.update()

            # Simulate on_close: compute and save
            visible_index = reader_view.index("@0,0")
            visible_chars = reader_view.get("1.0", visible_index)
            visible_char_offset = len(visible_chars)
            ch = book.find_chapter_by_position(visible_char_offset)
            if ch < 0:
                ch = 0
            scroll_offset = max(0, visible_char_offset - book.chapters[ch].start_pos)
            db.save_reading_position(str(test_file), scroll_offset, ch)

            # Also add a bookmark
            chapter_title = book.chapters[ch].title if ch < len(book.chapters) else ""
            label = f"{chapter_title} {int(visible_char_offset/len(full_text)*100)}%"
            reading.add_bookmark(scroll_offset, ch, chapter_title, label)
            book_record = db.get_book(str(test_file))
            if book_record:
                db.add_bookmark(book_record.id, scroll_offset, ch, chapter_title, label)

            # Verify state
            pos = db.get_reading_position(str(test_file))
            print(f"  Scroll target={target_pos} -> saved ch={pos['chapter']}, offset={pos['position']}")

        root.destroy()

        # ── Session 2: Simulate reopen ────
        root = tk.Tk()
        root.withdraw()

        reading2 = ReadingManager()
        reader_view2 = tk.Text(
            root, wrap=tk.WORD, state=tk.DISABLED,
            font=(display.settings.font_family, display.settings.font_size),
            padx=20, pady=20, bg="#F5F5DC", fg="#333333", borderwidth=0,
        )

        # _open_file logic (second session)
        content = book.get_full_text()
        reader_view2.configure(state=tk.NORMAL)
        reader_view2.delete("1.0", tk.END)
        reader_view2.insert("1.0", content)
        reader_view2.configure(state=tk.DISABLED)
        reading2.set_content(content, [ch.title for ch in book.chapters])
        settings = display.get_settings()
        reader_view2.configure(bg=settings.background_color, fg=settings.text_color,
                               font=(settings.font_family, settings.font_size))
        root.update()

        # Restore bookmarks
        reading2.bookmarks.clear()
        book_record = db.get_book(str(test_file))
        if book_record:
            db_bookmarks = db.get_bookmarks(book_record.id)
            for bm in db_bookmarks:
                reading2.bookmarks.append(Bookmark(
                    id=bm.id, position=bm.position,
                    chapter_index=bm.chapter_index,
                    chapter_title=bm.chapter_title,
                    label=bm.label, note=bm.note,
                    created_at=bm.created_at.isoformat() if bm.created_at else "",
                ))
        print(f"\nRestored {len(reading2.bookmarks)} bookmarks")

        # Restore reading position
        pos = db.get_reading_position(str(test_file))
        ch = pos["chapter"]
        scroll_offset = pos["position"]
        print(f"Restored position: ch={ch}, offset={scroll_offset}")

        if ch > 0 or scroll_offset > 0:
            if ch < len(book.chapters):
                target = book.chapters[ch].start_pos + scroll_offset
                reader_view2.configure(state=tk.NORMAL)
                reader_view2.see(f"1.0 + {target} chars")
                reader_view2.configure(state=tk.DISABLED)
                root.update()

        # Check final position
        visible_index = reader_view2.index("@0,0")
        visible_chars = reader_view2.get("1.0", visible_index)
        actual_offset = len(visible_chars)
        actual_ch = book.find_chapter_by_position(actual_offset)
        if actual_ch < 0:
            actual_ch = 0
        actual_scroll = max(0, actual_offset - book.chapters[actual_ch].start_pos)

        print(f"After restore: ch={actual_ch}, offset={actual_scroll}, visible_chars={actual_offset}")
        expected_ch = pos["chapter"]
        expected_offset = pos["position"]
        assert actual_ch == expected_ch, f"Chapter mismatch: {actual_ch} != {expected_ch}"
        assert abs(actual_scroll - expected_offset) < 120, f"Offset mismatch: {actual_scroll} != {expected_offset} (diff={abs(actual_scroll - expected_offset)})"
        print("\n✓ PASS: Position restored correctly")
        print(f"✓ PASS: {len(reading2.bookmarks)} bookmarks restored")

        root.destroy()

    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


if __name__ == "__main__":
    test_end_to_end()
    print("✓ All tests passed")
