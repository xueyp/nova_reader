"""
Main window - tkinter GUI with three-zone layout.
"""
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog
import os
from pathlib import Path

from src.reading.manager import Bookmark as ReadingBookmark


class MainWindow:
    """Novel Reader main window with three-zone layout."""

    def __init__(self, root):
        self.root = root
        self.root.minsize(800, 600)

        self._init_managers()
        self._restore_window_geometry()
        self._setup_menu_bar()
        self._setup_toolbar()
        self._setup_central_widget()
        self._setup_status_bar()
        self._setup_shortcuts()
        self._sidebar_notebook.select(1)  # default to TOC tab
        self._load_session()

    def _init_managers(self):
        from src.database.manager import get_database
        from src.display.engine import DisplayEngine
        from src.reading.manager import ReadingManager
        from src.editor.manager import EditorManager
        from src.library.manager import LibraryManager
        from src.ui.shortcuts import ShortcutManager
        from src.ui.components import NotificationManager
        from src.file_parser.registry import parse_file
        from src.ui.i18n import get_locale

        self.db = get_database()
        self.display = DisplayEngine()
        self.reading = ReadingManager()
        self.editor = EditorManager()
        self.library = LibraryManager()
        self.shortcuts = ShortcutManager()
        self.notifications = NotificationManager()
        self.parse_file = parse_file
        self.loc = get_locale()

        self.current_file_path = None

    # ─── Menu Bar ────────────────────────────────────────

    def _setup_menu_bar(self):
        loc = self.loc
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        file_menu = tk.Menu(menubar, tearoff=False)
        menubar.add_cascade(label=loc.t("_menu_file"), menu=file_menu)
        file_menu.add_command(label=loc.t("_menu_open"), accelerator="Ctrl+O", command=self._on_open)
        self._recent_menu = tk.Menu(file_menu, tearoff=False)
        file_menu.add_cascade(label=loc.t("_menu_open_recent"), menu=self._recent_menu)
        file_menu.add_separator()
        file_menu.add_command(label=loc.t("_menu_close"), accelerator="Ctrl+W", command=self._on_close)
        file_menu.add_separator()
        file_menu.add_command(label=loc.t("_menu_exit"), accelerator="Ctrl+Q", command=self.on_close)

        view_menu = tk.Menu(menubar, tearoff=False)
        menubar.add_cascade(label=loc.t("_menu_view"), menu=view_menu)
        view_menu.add_command(label=loc.t("_menu_toggle_sidebar"), accelerator="Ctrl+Shift+B", command=self._on_toggle_sidebar)
        view_menu.add_separator()
        view_menu.add_command(label=loc.t("_menu_fullscreen"), accelerator="F11", command=self._on_fullscreen)
        view_menu.add_command(label=loc.t("_menu_always_on_top"), accelerator="Ctrl+Shift+T", command=self._on_always_on_top)
        view_menu.add_separator()
        view_menu.add_command(label=loc.t("_menu_theme"), command=self._on_theme_selector)

        reading_menu = tk.Menu(menubar, tearoff=False)
        menubar.add_cascade(label=loc.t("_menu_reading"), menu=reading_menu)
        reading_menu.add_command(label=loc.t("_menu_add_bookmark"), accelerator="Ctrl+D", command=self._on_add_bookmark)
        reading_menu.add_command(label=loc.t("_menu_show_bookmarks"), command=self._on_show_bookmarks)

        tools_menu = tk.Menu(menubar, tearoff=False)
        menubar.add_cascade(label=loc.t("_menu_tools"), menu=tools_menu)
        tools_menu.add_separator()
        tools_menu.add_command(label=loc.t("_menu_encoding"), command=self._on_encoding_selector)

        settings_menu = tk.Menu(menubar, tearoff=False)
        menubar.add_cascade(label=loc.t("_menu_settings"), menu=settings_menu)
        settings_menu.add_command(label="Language / 语言", command=self._on_language)
        settings_menu.add_separator()
        settings_menu.add_command(label=loc.t("_menu_about"), command=self._on_about)

        self._menubar = menubar
        self._file_menu = file_menu

    # ─── Toolbar ─────────────────────────────────────────

    def _setup_toolbar(self):
        loc = self.loc
        toolbar = ttk.Frame(self.root)
        toolbar.pack(side=tk.TOP, fill=tk.X)

        ttk.Button(toolbar, text=loc.t("_tb_open"), command=self._on_open).pack(side=tk.LEFT, padx=1)
        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, padx=2, fill=tk.Y)
        ttk.Button(toolbar, text=loc.t("_tb_bookmark"), command=self._on_add_bookmark).pack(side=tk.LEFT, padx=1)
        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, padx=2, fill=tk.Y)
        ttk.Button(toolbar, text=loc.t("_tb_themes"), command=self._on_theme_selector).pack(side=tk.LEFT, padx=1)
        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, padx=2, fill=tk.Y)
        ttk.Button(toolbar, text=loc.t("_tb_font"), command=self._on_font_settings).pack(side=tk.LEFT, padx=1)

        self._toolbar = toolbar

    # ─── Central Widget ──────────────────────────────────

    def _setup_central_widget(self):
        self._paned = tk.PanedWindow(self.root, orient=tk.HORIZONTAL, sashrelief=tk.RAISED, sashwidth=4)
        self._paned.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        self._setup_sidebar()

        self._content_frame = ttk.Frame(self._paned)

        reader_frame = ttk.Frame(self._content_frame)
        self._reader_view = tk.Text(
            reader_frame, wrap=tk.WORD, state=tk.DISABLED,
            font=(self.display.settings.font_family, self.display.settings.font_size),
            padx=20, pady=20,
            bg="#F5F5DC", fg="#333333", borderwidth=0,
            undo=True,
        )
        reader_scrollbar = ttk.Scrollbar(reader_frame, orient=tk.VERTICAL, command=self._reader_view.yview)
        self._reader_view.configure(yscrollcommand=reader_scrollbar.set)
        self._reader_view.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        reader_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        reader_frame.pack(fill=tk.BOTH, expand=True)

        self._paned.add(self._content_frame)

    def _setup_sidebar(self):
        loc = self.loc
        sidebar = ttk.Frame(self._paned, width=250)
        sidebar.pack_propagate(False)

        # Notebook with Bookshelf + TOC tabs
        self._sidebar_notebook = ttk.Notebook(sidebar)
        self._sidebar_notebook.pack(fill=tk.BOTH, expand=True)

        # ─── Bookshelf tab ───
        shelf_frame = ttk.Frame(self._sidebar_notebook)

        list_frame = ttk.Frame(shelf_frame)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=4, pady=4)
        columns = ("title",)
        self._book_list = ttk.Treeview(list_frame, columns=columns, show="headings", selectmode="browse")
        self._book_list.heading("title", text=loc.t("_sidebar_title_col"))
        self._book_list.column("title", width=210)
        self._book_list.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        book_scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self._book_list.yview)
        self._book_list.configure(yscrollcommand=book_scrollbar.set)
        book_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self._book_list.bind("<Double-1>", self._on_book_selected)
        self._book_list.bind("<Delete>", lambda e: self._on_remove_book())
        self._book_context_menu = tk.Menu(self._book_list, tearoff=False)
        self._book_context_menu.add_command(label=loc.t("_menu_remove"), command=self._on_remove_book)
        self._book_list.bind("<Button-3>", self._on_book_context_menu)

        self._sidebar_notebook.add(shelf_frame, text=loc.t("_tab_bookshelf"))

        # ─── TOC tab ───
        toc_frame = ttk.Frame(self._sidebar_notebook)
        toc_columns = ("title",)
        self._toc_tree = ttk.Treeview(toc_frame, columns=toc_columns, show="headings", selectmode="browse")
        self._toc_tree.heading("title", text=loc.t("_toc_heading_title"))
        self._toc_tree.column("title", width=210)
        self._toc_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        toc_scrollbar = ttk.Scrollbar(toc_frame, orient=tk.VERTICAL, command=self._toc_tree.yview)
        self._toc_tree.configure(yscrollcommand=toc_scrollbar.set)
        toc_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self._toc_tree.bind("<<TreeviewSelect>>", self._on_toc_selected)
        self._toc_tree.tag_configure("current", background="#0078d4", foreground="white")

        self._sidebar_notebook.add(toc_frame, text=loc.t("_tab_toc"))

        # ─── Bookmarks tab ───
        bm_frame = ttk.Frame(self._sidebar_notebook)
        bm_columns = ("label",)
        self._bm_tree = ttk.Treeview(bm_frame, columns=bm_columns, show="headings", selectmode="browse")
        self._bm_tree.heading("label", text=loc.t("_bm_col_name"))
        self._bm_tree.column("label", width=210)
        self._bm_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        bm_scrollbar = ttk.Scrollbar(bm_frame, orient=tk.VERTICAL, command=self._bm_tree.yview)
        self._bm_tree.configure(yscrollcommand=bm_scrollbar.set)
        bm_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self._bm_tree.bind("<<TreeviewSelect>>", self._on_bookmark_selected)
        self._bm_tree.bind("<Delete>", lambda e: self._on_delete_bookmark())
        self._bm_context_menu = tk.Menu(self._bm_tree, tearoff=False)
        self._bm_context_menu.add_command(label=loc.t("_menu_close"), command=self._on_delete_bookmark)
        self._bm_tree.bind("<Button-3>", self._on_bm_context_menu)

        self._sidebar_notebook.add(bm_frame, text=loc.t("_tab_bookmarks"))

        self._paned.add(sidebar, minsize=180)
        self._sidebar = sidebar

    # ─── Status Bar ──────────────────────────────────────

    def _setup_status_bar(self):
        status_frame = ttk.Frame(self.root)
        status_frame.pack(side=tk.BOTTOM, fill=tk.X)

        self._status_file = ttk.Label(status_frame, text=self.loc.t("_status_no_file"), relief=tk.SUNKEN, anchor=tk.W)
        self._status_file.pack(side=tk.LEFT, fill=tk.X, expand=True)

        self._status_position = ttk.Label(status_frame, text="", relief=tk.SUNKEN, width=20, anchor=tk.W)
        self._status_position.pack(side=tk.LEFT)

        self._status_encoding = ttk.Label(status_frame, text="", relief=tk.SUNKEN, width=16, anchor=tk.W)
        self._status_encoding.pack(side=tk.LEFT)

        self._status_progress = ttk.Progressbar(status_frame, length=150, mode="determinate")
        self._status_progress.pack(side=tk.RIGHT, padx=2)

        self._status_frame = status_frame

    # ─── Shortcuts ───────────────────────────────────────

    def _setup_shortcuts(self):
        root = self.root
        root.bind_all("<Control-o>", lambda e: self._on_open())
        root.bind_all("<Control-w>", lambda e: self._on_close())
        root.bind_all("<Control-q>", lambda e: self.on_close())
        root.bind_all("<Control-Shift-B>", lambda e: self._on_toggle_sidebar())
        root.bind_all("<F11>", lambda e: self._on_fullscreen())
        root.bind_all("<Control-Shift-T>", lambda e: self._on_always_on_top())
        root.bind_all("<Control-d>", lambda e: self._on_add_bookmark())
        root.bind_all("<Prior>", lambda e: self._on_navigate(-1))
        root.bind_all("<Next>", lambda e: self._on_navigate(1))

    # ─── Event Handlers ─────────────────────────────────

    def _on_open(self):
        loc = self.loc
        ebooks = loc.t("_dialog_open_types_ebooks")
        allf = loc.t("_dialog_open_types_all")
        path = filedialog.askopenfilename(
            title=loc.t("_dialog_open_title"),
            filetypes=[(ebooks, "*.txt *.epub *.mobi *.azw *.azw3 *.prc *.rtf *.doc"), (allf, "*.*")]
        )
        if path:
            self._open_file(path)

    def _open_file(self, path):
        loc = self.loc
        try:
            book = self.parse_file(Path(path))
            self.current_file_path = path
            self._current_book = book

            content = book.get_full_text()
            self._reader_view.configure(state=tk.NORMAL)
            self._reader_view.delete("1.0", tk.END)
            self._reader_view.insert("1.0", content)
            self._reader_view.configure(state=tk.DISABLED)
            self.reading.set_content(content, [ch.title for ch in book.chapters])
            self._apply_display_theme()

            size = os.path.getsize(path)
            if size < 1048576:
                size_str = f"{size / 1024:.1f}KB"
            else:
                size_str = f"{size / 1048576:.1f}MB"
            self._status_file.config(text=f"{Path(path).name} | {size_str} | {book.metadata.file_format}")
            self._status_encoding.config(text=f"{loc.t('_status_enc')}: {book.metadata.encoding or 'auto'}")
            self._status_position.config(text=f"{loc.t('_status_words')}: {book.metadata.word_count}")

            self.library.add_recent(path, book.metadata.title)
            self.library.import_file(path)
            self._update_recent_menu()
            self._refresh_book_list()
            self._build_toc_tree()

            self.db.add_recent_file(path, book.metadata.title)

            # Restore bookmarks from DB
            self.reading.bookmarks.clear()
            book_record = self.db.get_or_create_book(path)
            if book_record:
                db_bookmarks = self.db.get_bookmarks(book_record.id)
                for bm in db_bookmarks:
                    self.reading.bookmarks.append(ReadingBookmark(
                        id=bm.id,
                        position=bm.position,
                        chapter_index=bm.chapter_index,
                        chapter_title=bm.chapter_title,
                        label=bm.label,
                        note=bm.note,
                        created_at=bm.created_at.isoformat() if bm.created_at else "",
                    ))
            self._refresh_bookmark_list()

            pos = self.db.get_reading_position(path)
            ch = pos.get("chapter", 0)
            scroll_offset = pos.get("position", 0)
            if ch > 0 or scroll_offset > 0:
                self.reading.goto_chapter(ch)
                if ch < len(book.chapters):
                    target = book.chapters[ch].start_pos + scroll_offset
                    self._reader_view.configure(state=tk.NORMAL)
                    self._reader_view.see(f"1.0 + {target} chars")
                    self._reader_view.configure(state=tk.DISABLED)
                    self.reading.state.scroll_position = scroll_offset
                    self._highlight_toc_chapter(ch)
                    self._status_position.config(text=f"{loc.t('_chapter_label')} {ch + 1}/{len(book.chapters)}")

            self.notifications.success(f"{loc.t('_notify_opened')}: {book.metadata.title}")

        except Exception as e:
            self.notifications.error(f"{loc.t('_notify_open_failed')}: {str(e)}")

    def _on_close(self):
        if self.editor.is_dirty:
            self.editor.save()
        self.current_file_path = None
        self._reader_view.configure(state=tk.NORMAL)
        self._reader_view.delete("1.0", tk.END)
        self._reader_view.configure(state=tk.DISABLED)
        self._status_file.config(text=self.loc.t("_status_no_file"))

    def _on_navigate(self, direction):
        if direction > 0:
            self.reading.next_page()
        else:
            self.reading.prev_page()
        self._update_reader_position()

    def _on_toggle_sidebar(self):
        if self._sidebar.winfo_viewable():
            self._paned.forget(self._sidebar)
        else:
            self._paned.add(self._sidebar, minsize=180)

    def _on_fullscreen(self):
        self.root.attributes("-fullscreen", not self.root.attributes("-fullscreen"))

    def _on_always_on_top(self):
        is_top = self.root.attributes("-topmost")
        self.root.attributes("-topmost", not is_top)

    def _on_theme_selector(self):
        themes = self.display.get_themes()
        names = [t["name"] for t in themes]
        if not names:
            return
        name = simpledialog.askstring(
            self.loc.t("_dialog_theme_title"),
            f"Theme ({', '.join(names)}):", parent=self.root)
        if name and name in names:
            idx = names.index(name)
            self.display.set_theme(idx)
            self._apply_display_theme()

    def _on_auto_scroll(self):
        active = self.reading.toggle_auto_scroll()
        self.notifications.info(
            self.loc.t("_notify_autoscroll_on") if active else self.loc.t("_notify_autoscroll_off"))

    def _on_goto_line(self):
        loc = self.loc
        text = simpledialog.askstring(loc.t("_dialog_goto_title"), loc.t("_dialog_goto_prompt"), parent=self.root)
        if text:
            try:
                self.reading.goto_line(int(text))
            except ValueError:
                pass

    def _on_add_bookmark(self):
        if not self.current_file_path:
            return
        book = self._current_book
        if not book:
            return

        # Get visible position from text widget
        visible_index = self._reader_view.index("@0,0")
        content = self._reader_view.get("1.0", visible_index)
        visible_char_offset = len(content)

        # Find which chapter this position belongs to
        ch = book.find_chapter_by_position(visible_char_offset)
        if ch < 0:
            ch = 0
        scroll_offset = max(0, visible_char_offset - book.chapters[ch].start_pos)

        # Label: chapter title + percentage
        total = len(book.get_full_text())
        pct = int(visible_char_offset / total * 100) if total > 0 else 0
        chapter_title = book.chapters[ch].title if ch < len(book.chapters) else ""
        label = f"{Path(self.current_file_path).stem} - {chapter_title} {pct}%"

        bookmark = self.reading.add_bookmark(scroll_offset, ch, chapter_title, label)
        book_record = self.db.get_or_create_book(self.current_file_path)
        if book_record:
            self.db.add_bookmark(book_record.id, scroll_offset, ch, chapter_title, label)
        self._refresh_bookmark_list()
        self.notifications.success(self.loc.t("_notify_bookmark_added"))

    def _on_show_bookmarks(self):
        bookmarks = self.reading.get_bookmarks()
        if not bookmarks:
            self.notifications.info(self.loc.t("_notify_no_bookmarks"))
            return
        loc = self.loc
        items = []
        for i, b in enumerate(bookmarks, 1):
            ch_info = f"{loc.t('_chapter_label')} {b.chapter_index + 1}"
            items.append(f"{i}. {b.label} ({ch_info})")
        choice = simpledialog.askstring(
            loc.t("_dialog_bookmarks_title"),
            loc.t("_dialog_bookmarks_prompt") + "\n" + "\n".join(items),
            parent=self.root)
        if choice:
            try:
                idx = int(choice.strip()) - 1
                if 0 <= idx < len(bookmarks):
                    bm = bookmarks[idx]
                    self._navigate_to_bookmark(bm)
            except ValueError:
                pass

    def _navigate_to_bookmark(self, bm):
        book = self._current_book
        if not book:
            return
        self.reading.goto_chapter(bm.chapter_index)
        target = book.chapters[bm.chapter_index].start_pos + bm.position if bm.chapter_index < len(book.chapters) else bm.position
        self.reading.state.scroll_position = bm.position
        self._reader_view.configure(state=tk.NORMAL)
        self._reader_view.see(f"1.0 + {target} chars")
        self._reader_view.configure(state=tk.DISABLED)
        self._highlight_toc_chapter(bm.chapter_index)
        self.notifications.info(f"{self.loc.t('_chapter_label')} {bm.chapter_index + 1} | {bm.label}")

    def _on_font_settings(self):
        loc = self.loc
        settings = self.display.get_settings()

        dialog = tk.Toplevel(self.root)
        dialog.title(loc.t("_dialog_font_title"))
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()

        frame = ttk.Frame(dialog, padding=12)
        frame.pack()

        ttk.Label(frame, text=loc.t("_dialog_font_family")).grid(row=0, column=0, sticky=tk.W, pady=4)
        default_fonts = [
            "SimSun", "SimHei", "KaiTi", "FangSong", "Microsoft YaHei",
            "Arial", "Times New Roman", "Courier New", "Consolas",
        ]
        family_var = tk.StringVar(value=settings.font_family)
        family_combo = ttk.Combobox(frame, textvariable=family_var, values=default_fonts)
        family_combo.grid(row=0, column=1, sticky=tk.EW, padx=4, pady=4)

        ttk.Label(frame, text=loc.t("_dialog_font_size")).grid(row=1, column=0, sticky=tk.W, pady=4)
        size_var = tk.IntVar(value=settings.font_size)
        size_spin = ttk.Spinbox(frame, from_=8, to=48, textvariable=size_var, width=5)
        size_spin.grid(row=1, column=1, sticky=tk.W, padx=4, pady=4)

        def preview(*_):
            try:
                family = family_var.get()
                size = size_var.get()
                self._reader_view.configure(font=(family, size))
            except (tk.TclError, ValueError):
                pass

        family_combo.bind("<<ComboboxSelected>>", preview)
        size_spin.bind("<KeyRelease>", preview)
        ttk.Button(frame, text=loc.t("_menu_preferences"), command=preview).grid(row=2, column=0, columnspan=2, pady=4)

        def apply():
            try:
                family = family_var.get()
                size = size_var.get()
                self.display.settings.font_family = family
                self.display.settings.font_size = size
                self.display._save()
                self._apply_display_theme()
                dialog.destroy()
            except (tk.TclError, ValueError):
                pass

        ttk.Button(frame, text="OK", command=apply).grid(row=3, column=0, columnspan=2, pady=4)

    def _on_toggle_media(self):
        pass

    def _on_show_library(self):
        self._refresh_book_list()

    def _on_encoding_selector(self):
        from src.encoding.detection import get_supported_encodings
        encodings = get_supported_encodings()
        enc = simpledialog.askstring(
            self.loc.t("_dialog_encoding_title"),
            f"Select ({', '.join(encodings[:10])}...):", parent=self.root)
        if enc and self.current_file_path:
            from src.file_parser.txt_parser import TxtParser
            parser = TxtParser()
            book = parser.reparse_with_encoding(Path(self.current_file_path), enc)
            self._reader_view.configure(state=tk.NORMAL)
            self._reader_view.delete("1.0", tk.END)
            self._reader_view.insert("1.0", book.get_full_text())
            self._reader_view.configure(state=tk.DISABLED)

    def _on_open_settings(self):
        self.notifications.info(self.loc.t("_notify_settings_placeholder"))

    def _on_shortcut_settings(self):
        self.notifications.info(self.loc.t("_notify_shortcuts_placeholder"))

    def _on_about(self):
        loc = self.loc
        messagebox.showinfo(loc.t("_about_title"), loc.t("_about_text"))

    def _on_language(self):
        from tkinter import messagebox as mb
        result = mb.askyesno(
            "Language / 语言",
            "Switch to 切换到中文? (Restart 重启后生效 after restart)"
        )
        lang = "zh_CN" if result else "en_US"
        self.loc.set_locale(lang)
        self.notifications.info(self.loc.t("_notify_language_changed"))

    # Sidebar handlers
    def _on_book_selected(self, event):
        sel = self._book_list.selection()
        if sel:
            values = self._book_list.item(sel[0], "values")
            # Need to get path from stored data; store path in tags
            for item in self._book_list.get_children():
                if self._book_list.item(item, "values") == values:
                    path = self._book_list.item(item, "tags")[0] if self._book_list.item(item, "tags") else None
                    if path and os.path.exists(path):
                        self._open_file(path)
                    break

    def _on_remove_book(self):
        sel = self._book_list.selection()
        if not sel:
            return
        item = self._book_list.item(sel[0])
        tags = item.get("tags", ())
        if tags:
            file_path = tags[0]
            if file_path == self.current_file_path:
                self._on_close()
            self.library.remove_book(file_path)
            self._refresh_book_list()

    def _on_book_context_menu(self, event):
        sel = self._book_list.identify_row(event.y)
        if sel:
            self._book_list.selection_set(sel)
            self._book_context_menu.tk_popup(event.x_root, event.y_root)

    # ─── Helpers ─────────────────────────────────────────

    def _apply_display_theme(self):
        settings = self.display.get_settings()
        bg = settings.background_color
        fg = settings.text_color
        self._reader_view.configure(bg=bg, fg=fg, font=(settings.font_family, settings.font_size))

    def _update_reader_position(self):
        state = self.reading.state
        self._status_position.config(
            text=f"{self.loc.t('_status_page')} {state.current_page + 1}/{state.total_pages}")

    def _update_recent_menu(self):
        self._recent_menu.delete(0, tk.END)
        for entry in self.library.get_recent_files(10):
            path = entry["path"]
            self._recent_menu.add_command(label=entry["title"], command=lambda p=path: self._open_file(p))

    def _refresh_book_list(self):
        for item in self._book_list.get_children():
            self._book_list.delete(item)
        books = self.library.get_books()
        for book in books:
            self._book_list.insert("", tk.END, values=(book.title,), tags=(book.file_path,))

    def _build_toc_tree(self):
        for item in self._toc_tree.get_children():
            self._toc_tree.delete(item)
        book = getattr(self, '_current_book', None)
        if not book or not book.chapters:
            return
        for i, ch in enumerate(book.chapters):
            indent = "  " * (ch.level - 1) if ch.level > 1 else ""
            self._toc_tree.insert("", tk.END, values=(indent + ch.title,), tags=(i,))

    def _highlight_toc_chapter(self, idx):
        for item in self._toc_tree.get_children():
            tags = self._toc_tree.item(item, "tags")
            if tags and tags[0] == idx:
                self._toc_tree.selection_set(item)
                self._toc_tree.see(item)
                return

    def _on_toc_selected(self, event):
        sel = self._toc_tree.selection()
        if not sel:
            return
        item = self._toc_tree.item(sel[0])
        tags = item.get("tags", ())
        if tags:
            idx = tags[0]
            book = getattr(self, '_current_book', None)
            if book and 0 <= idx < len(book.chapters):
                ch = book.chapters[idx]
                self._reader_view.configure(state=tk.NORMAL)
                # Scroll to chapter position in the raw text
                self._reader_view.see(f"1.0 + {ch.start_pos} chars")
                self._reader_view.configure(state=tk.DISABLED)
                self.reading.goto_chapter(idx)
                self._highlight_toc_chapter(idx)
                self._status_position.config(
                    text=f"{self.loc.t('_chapter_label')} {idx + 1}/{len(book.chapters)}")

    def _refresh_bookmark_list(self):
        self._bm_tree.delete(*self._bm_tree.get_children())
        for bm in self.reading.get_bookmarks():
            self._bm_tree.insert("", tk.END, values=(bm.label,), tags=(str(bm.id),))

    def _on_bookmark_selected(self, event):
        sel = self._bm_tree.selection()
        if not sel:
            return
        item = self._bm_tree.item(sel[0])
        tags = item.get("tags", ())
        if tags:
            bm_id = int(tags[0])
            for bm in self.reading.get_bookmarks():
                if bm.id == bm_id:
                    self._navigate_to_bookmark(bm)
                    return

    def _on_delete_bookmark(self):
        sel = self._bm_tree.selection()
        if not sel:
            return
        item = self._bm_tree.item(sel[0])
        tags = item.get("tags", ())
        if tags:
            bm_id = int(tags[0])
            self.reading.bookmarks = [b for b in self.reading.bookmarks if b.id != bm_id]
            book_record = self.db.get_book(self.current_file_path)
            if book_record:
                self.db.delete_bookmark(bm_id)
            self._refresh_bookmark_list()

    def _on_bm_context_menu(self, event):
        sel = self._bm_tree.identify_row(event.y)
        if sel:
            self._bm_tree.selection_set(sel)
            self._bm_context_menu.tk_popup(event.x_root, event.y_root)

    def _restore_window_geometry(self):
        geom = self.display.get_window_geometry()
        if geom:
            x, y, w, h = geom
            self.root.geometry(f"{w}x{h}+{x}+{y}")
        else:
            self.root.geometry("1200x800")

    def _save_window_geometry(self):
        try:
            geom = self.root.geometry()
            parts = geom.split("+")
            if len(parts) == 3:
                size = parts[0].split("x")
                if len(size) == 2:
                    self.display.save_window_geometry(
                        int(parts[1]), int(parts[2]),
                        int(size[0]), int(size[1])
                    )
        except Exception:
            self.display.save_window_geometry(0, 0, 1200, 800)

    def _load_session(self):
        recent = self.library.get_recent_files()
        if recent:
            self._update_recent_menu()
        self._refresh_book_list()

        recent_files = self.db.get_recent_files(1)
        if recent_files:
            rf = recent_files[0]
            if os.path.exists(rf.file_path):
                self._restore_session(rf.file_path)

    def _restore_session(self, file_path):
        self._open_file(file_path)

    def on_close(self):
        try:
            self._save_window_geometry()
            if self.current_file_path:
                book = getattr(self, '_current_book', None)
                ch = 0
                scroll_offset = 0
                if book and book.chapters:
                    try:
                        visible_index = self._reader_view.index("@0,0")
                        content = self._reader_view.get("1.0", visible_index)
                        visible_char_offset = len(content)
                        ch = book.find_chapter_by_position(visible_char_offset)
                        if ch < 0:
                            ch = 0
                        scroll_offset = max(0, visible_char_offset - book.chapters[ch].start_pos)
                    except tk.TclError:
                        pass
                self.db.save_reading_position(self.current_file_path, scroll_offset, ch)
            self.display._save()
            if self.editor.is_dirty:
                self.editor.save()
        finally:
            self.root.destroy()
