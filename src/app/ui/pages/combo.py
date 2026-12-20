from ...core import video
from ...core.media import VIDEO_EXT
from ..widgets.music_picker import MusicPicker
from .tool_base import ToolPage


class ComboPage(ToolPage):
    title = "Combo: Percepat + BGM"
    accent = "#a855f7"
    extensions = VIDEO_EXT
    drop_text = "🚀 DROP VIDEO DI SINI\n(percepat + campur BGM, sekali render;\nBGM mengikuti durasi video, di-loop kalau lebih pendek)"

    def build_controls(self, parent) -> None:
        self.add_picker(parent, "Kecepatan", "combo_speed", ["1.5x", "2.0x", "3.0x"])
        # BGM khusus halaman ini (key settings sendiri) — tidak terhubung dengan halaman lain
        self.music = MusicPicker(parent, self.win, "combo_bgm_path", accent=self.accent)
        self.music.pack(fill="x", pady=(4, 0))

    def handle_files(self, files) -> None:
        audio = self.music.path
        if audio is None:
            self.reject("Pilih musik BGM dulu di kotak BGM")
            return
        factor = float(self.win.settings.get("combo_speed").rstrip("x"))
        ow = self.overwrite
        for src in files:
            self.submit(f"Combo {factor:.1f}x + BGM: {src.name}",
                        lambda ctx, src=src: video.combo_speed_bgm(src, audio, factor,
                                                                   ctx.ffmpeg_line, ctx.progress, ow))
