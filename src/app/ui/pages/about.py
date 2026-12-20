import customtkinter as ctk

from ...core.ffmpeg import ffmpeg_path
from ...meta import APP_NAME, APP_VERSION
from ...paths import DATA_DIR
from .base import BasePage


class AboutPage(BasePage):
    title = "Tentang"

    def build(self) -> None:
        ffmpeg = ffmpeg_path() or "TIDAK DITEMUKAN — taruh ffmpeg.exe di folder aplikasi atau pasang di PATH"
        lines = (f"{APP_NAME}  v{APP_VERSION}",
                 "Alat utilitas harian: konversi gambar & animasi, gabung/percepat video, tambah BGM.",
                 f"FFmpeg: {ffmpeg}",
                 f"Folder data: {DATA_DIR}")
        for text in lines:
            ctk.CTkLabel(self.body, text=text, justify="left", wraplength=640).pack(anchor="w", pady=4)
