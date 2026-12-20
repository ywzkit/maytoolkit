"""Pemilih musik BGM milik SATU halaman. Tiap halaman punya key settings sendiri, jadi tidak saling bergantung."""
from pathlib import Path

import customtkinter as ctk

from ...core.media import AUDIO_EXT
from .dropzone import DropZone


class MusicPicker(ctk.CTkFrame):
    def __init__(self, master, win, key: str, accent: str = "#10b981"):
        super().__init__(master, fg_color="transparent")
        self._win = win
        self._key = key
        self.zone = DropZone(self, win, "", AUDIO_EXT, self._on_paths, accent=accent, height=70, multiple=False)
        self.zone.pack(side="left", fill="x", expand=True)
        ctk.CTkButton(self, text="✕", width=40, fg_color=("gray70", "gray30"), hover_color=("gray60", "gray40"),
                      command=self.clear).pack(side="left", fill="y", padx=(8, 0))
        self._refresh()

    @property
    def path(self) -> Path | None:
        """Musik aktif (None bila belum dipilih atau filenya sudah hilang)."""
        value = self._win.settings.get(self._key)
        p = Path(value) if value else None
        return p if p and p.is_file() else None

    def clear(self) -> None:
        self._win.settings.set(self._key, "")
        self._refresh()

    def _on_paths(self, paths: list[Path]) -> None:
        audio = next((p for p in paths if p.suffix.lower() in AUDIO_EXT), None)
        if audio is None:
            self._win.toast("Format audio tidak didukung")
            return
        self._win.settings.set(self._key, str(audio))
        self._refresh()
        self._win.toast(f"BGM: {audio.name}")

    def _refresh(self) -> None:
        p = self.path
        if p:
            name = p.name if len(p.name) <= 42 else p.name[:39] + "…"
            self.zone.set_text(f"✅ BGM aktif: {name}\n(drop / klik untuk mengganti)")
        else:
            self.zone.set_text("🎵 DROP MUSIK BGM DI SINI\n(atau klik untuk memilih file)")
