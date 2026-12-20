from ...core import video
from ...core.media import VIDEO_EXT
from ..widgets.music_picker import MusicPicker
from .tool_base import ToolPage


class BgmPage(ToolPage):
    title = "Tambah BGM"
    accent = "#10b981"
    extensions = VIDEO_EXT
    drop_text = "🎬 DROP VIDEO DI SINI\n(audio asli diganti BGM; BGM mengikuti durasi video,\ndi-loop kalau lebih pendek; video tidak di-render ulang)"

    def build_controls(self, parent) -> None:
        self.music = MusicPicker(parent, self.win, "bgm_path", accent=self.accent)
        self.music.pack(fill="x", pady=(4, 0))

    def handle_files(self, files) -> None:
        audio = self.music.path
        if audio is None:
            self.reject("Pilih musik BGM dulu di kotak BGM")
            return
        ow = self.overwrite
        for src in files:
            self.submit(f"Pasang BGM '{audio.name}': {src.name}",
                        lambda ctx, src=src: video.add_bgm(src, audio, ctx.ffmpeg_line, ctx.progress, ow))
