"""Dasar halaman 'alat': (kontrol) + dropzone + progress bar + log. Subclass cukup mengisi:

    accent, drop_text, extensions     atribut tampilan & jenis file
    build_controls(parent)            pengaturan khusus halaman (opsional)
    handle_files(files)               dipanggil OTOMATIS setelah file di-drop (sudah difilter & diurutkan natural)

Di handle_files, kirim pekerjaan lewat `self.submit(judul, job)`; `job(ctx)` jalan di thread latar dan
boleh memakai `ctx.log(...)`, `ctx.ffmpeg_line(...)`, `ctx.progress(0..1)`. Nilai yang di-return job
ditampilkan sebagai hasil. Job per halaman diantre dan dijalankan satu per satu.
"""
from typing import Callable

import customtkinter as ctk

from ...core.logger import get_logger
from ...core.media import natural_sorted
from ...core.worker import JobQueue
from ..widgets.dropzone import DropZone
from ..widgets.log_panel import LogPanel
from .base import BasePage

log = get_logger(__name__)


class JobContext:
    """Dipakai di thread latar; semua method aman dipanggil dari thread mana pun."""

    def __init__(self, page: "ToolPage"):
        self._page = page

    def log(self, message: str) -> None:
        self._page.win.run_on_ui(lambda: self._page.say(message))

    def ffmpeg_line(self, line: str) -> None:
        self.log(f"[FFmpeg] {line}")

    def progress(self, value: float) -> None:
        self._page.win.run_on_ui(lambda: self._page.progress.set(max(0.0, min(1.0, value))))


class ToolPage(BasePage):
    accent = "#3abff8"
    drop_text = "📂 DROP FILE DI SINI\n(atau klik untuk memilih file)"
    extensions: tuple[str, ...] = ()
    drop_height = 110

    # ---------- kerangka halaman ----------
    def build(self) -> None:
        self._queue = JobQueue(self.win.run_on_ui, on_start=self._job_start, on_done=self._job_done,
                               on_error=self._job_error, on_idle=self._job_idle)
        self._ctx = JobContext(self)

        self.build_controls(self.body)

        self.dropzone = DropZone(self.body, self.win, self.drop_text, self.extensions, self._on_paths,
                                 accent=self.accent, height=self.drop_height)
        self.dropzone.pack(fill="x", pady=(10, 8))

        self.progress = ctk.CTkProgressBar(self.body, height=8, progress_color=self.accent)
        self.progress.set(0)
        self.progress.pack(fill="x", pady=(0, 8))

        self.log_panel = LogPanel(self.body)
        self.log_panel.pack(fill="both", expand=True)
        self.say("Siap. Drop file ke area di atas (atau klik area itu untuk memilih file) — langsung diproses.")

    def build_controls(self, parent) -> None:
        """Isi pengaturan khusus halaman (opsional)."""

    def handle_files(self, files: list) -> None:
        raise NotImplementedError

    # ---------- util untuk subclass ----------
    @property
    def overwrite(self) -> bool:
        """Pengaturan 'timpa hasil lama'. Baca saat file di-drop, lalu teruskan ke core."""
        return bool(self.win.settings.get("overwrite_output"))

    def say(self, message: str) -> None:
        """Tulis ke kotak log (thread UI)."""
        log.info(message)
        self.log_panel.add(message)

    def reject(self, message: str) -> None:
        self.say(f"ERROR: {message}")
        self.win.toast(message)

    def submit(self, title: str, job: Callable[[JobContext], object]) -> None:
        ahead = self._queue.add(title, lambda: job(self._ctx))
        if ahead:
            self.say(f"Antre (di belakang {ahead} pekerjaan): {title}")

    def add_slider(self, parent, text: str, key: str, lo: float, hi: float, steps: int, fmt: str):
        s = self.win.settings
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x", pady=4)
        ctk.CTkLabel(row, text=text, width=110, anchor="w").pack(side="left")
        value = ctk.CTkLabel(row, width=90, anchor="e")
        value.pack(side="right")
        slider = ctk.CTkSlider(row, from_=lo, to=hi, number_of_steps=steps, button_color=self.accent,
                               button_hover_color=self.accent, progress_color=self.accent)
        slider.set(float(s.get(key)))
        slider.pack(side="left", fill="x", expand=True, padx=8)
        value.configure(text=fmt.format(slider.get()))

        def changed(v: float) -> None:
            s.data[key] = float(v)              # simpan ke disk saat slider dilepas (bukan tiap geseran)
            value.configure(text=fmt.format(v))

        slider.configure(command=changed)
        slider.bind("<ButtonRelease-1>", lambda _e: s.save(), add=True)
        return slider

    def add_picker(self, parent, text: str, key: str, values: list[str]):
        s = self.win.settings
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x", pady=4)
        ctk.CTkLabel(row, text=text, width=110, anchor="w").pack(side="left")
        seg = ctk.CTkSegmentedButton(row, values=values, selected_color=self.accent,
                                     selected_hover_color=self.accent, command=lambda v: s.set(key, v))
        current = s.get(key)
        seg.set(current if current in values else values[0])
        seg.pack(side="left", fill="x", expand=True, padx=8)
        return seg

    # ---------- alur drop -> filter -> proses ----------
    def _on_paths(self, paths: list) -> None:
        valid = [p for p in paths if p.suffix.lower() in self.extensions and p.is_file()]
        skipped = len(paths) - len(valid)
        if not valid:
            self.reject("Tidak ada file yang didukung di halaman ini")
            return
        if skipped:
            self.say(f"{skipped} file dilewati (format tidak didukung di halaman ini)")
        self.handle_files(natural_sorted(valid))

    # ---------- siklus job ----------
    def _job_start(self, title: str) -> None:
        self.progress.set(0)
        self.say(f"▶ {title}")

    def _job_done(self, title: str, result) -> None:
        self.progress.set(1)
        self.say(f"SUKSES: {result}")
        self.win.toast("Selesai ✔")

    def _job_error(self, title: str, error: Exception) -> None:
        self.say(f"GAGAL: {error}")
        self.win.toast("Gagal — lihat log")

    def _job_idle(self) -> None:
        self.after(3000, self._reset_progress)

    def _reset_progress(self) -> None:
        if not self._queue.busy:
            self.progress.set(0)
