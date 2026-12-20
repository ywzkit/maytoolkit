from ...core import video
from ...core.media import VIDEO_EXT
from .tool_base import ToolPage


class MergePage(ToolPage):
    title = "Gabung Video"
    accent = "#3abff8"
    extensions = VIDEO_EXT
    drop_height = 130
    drop_text = "📂 DROP BANYAK VIDEO DI SINI (minimal 2)\n(diurutkan berdasarkan nama; tanpa render ulang)"

    def handle_files(self, files) -> None:
        if len(files) < 2:
            self.reject("Minimal 2 video untuk digabung")
            return
        ow = self.overwrite
        self.submit(f"Gabung {len(files)} video",
                    lambda ctx: video.merge_videos(files, ctx.ffmpeg_line, ctx.progress, ow))
