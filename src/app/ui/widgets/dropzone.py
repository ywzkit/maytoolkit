"""Area drag & drop (tkinterdnd2). Klik area = buka dialog pilih file (cadangan bila DnD tidak tersedia)."""
from pathlib import Path
from tkinter import filedialog
from typing import Callable

import customtkinter as ctk

try:
    from tkinterdnd2 import DND_FILES
except ImportError:  # pragma: no cover
    DND_FILES = "DND_Files"


class DropZone(ctk.CTkFrame):
    """`on_paths(list[Path])` dipanggil saat file di-drop atau dipilih lewat dialog (belum difilter)."""

    def __init__(self, master, win, text: str, extensions: tuple[str, ...], on_paths: Callable[[list[Path]], None],
                 accent: str = "#3abff8", height: int = 110, multiple: bool = True):
        super().__init__(master, height=height, corner_radius=10, border_width=2, border_color=accent,
                         fg_color=("#e5e7eb", "#222630"))
        self._accent = accent
        self._extensions = extensions
        self._on_paths = on_paths
        self._multiple = multiple
        self.pack_propagate(False)

        self.label = ctk.CTkLabel(self, text=text, font=ctk.CTkFont(size=12, weight="bold"), justify="center",
                                  text_color=("gray30", "#a6adbb"))
        self.label.place(relx=0.5, rely=0.5, anchor="center")

        if getattr(win, "dnd_ok", False):
            self.drop_target_register(DND_FILES)
            self.dnd_bind("<<DropEnter>>", self._enter)
            self.dnd_bind("<<DropLeave>>", self._leave)
            self.dnd_bind("<<Drop>>", self._drop)
        for widget in (self, self.label):
            widget.bind("<Button-1>", self._browse)

    def set_text(self, text: str) -> None:
        self.label.configure(text=text)

    # ---------- event ----------
    def _enter(self, event):
        self.configure(border_color="#ffffff")
        return event.action

    def _leave(self, event):
        self.configure(border_color=self._accent)
        return event.action

    def _drop(self, event):
        self.configure(border_color=self._accent)
        paths = [Path(p) for p in self.tk.splitlist(event.data)]   # splitlist: aman untuk path ber-spasi/kurung
        if paths:
            self._on_paths(paths)
        return event.action

    def _browse(self, _event=None) -> None:
        patterns = tuple(f"*{e}" for e in self._extensions) or ("*.*",)
        types = [("File yang didukung", patterns), ("Semua file", "*.*")]
        parent = self.winfo_toplevel()
        if self._multiple:
            names = filedialog.askopenfilenames(parent=parent, filetypes=types)
        else:
            name = filedialog.askopenfilename(parent=parent, filetypes=types)
            names = (name,) if name else ()
        if names:
            self._on_paths([Path(n) for n in names])
