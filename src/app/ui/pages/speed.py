from ...core import video
from ...core.media import VIDEO_EXT
from .tool_base import ToolPage


class SpeedPage(ToolPage):
    title = "Percepat Video"
    accent = "#f43f5e"
    extensions = VIDEO_EXT
    drop_height = 130
    drop_text = "📂 DROP VIDEO DI SINI\n(satu atau banyak — masing-masing jadi file sendiri)"

    def build_controls(self, parent) -> None:
        self.add_picker(parent, "Kecepatan", "speed_factor", ["1.5x", "2.0x", "3.0x"])

    def handle_files(self, files) -> None:
        factor = float(self.win.settings.get("speed_factor").rstrip("x"))
        ow = self.overwrite
        for src in files:
            self.submit(f"Percepat {factor:.1f}x: {src.name}",
                        lambda ctx, src=src: video.speed_video(src, factor, ctx.ffmpeg_line, ctx.progress, ow))
