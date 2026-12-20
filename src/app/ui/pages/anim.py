from ...core import imaging
from ...core.media import ANIM_EXT
from .tool_base import ToolPage


class AnimPage(ToolPage):
    title = "Animasi"
    accent = "#f43f5e"
    extensions = ANIM_EXT
    drop_text = "🎞️ DROP BANYAK FOTO (minimal 2)\n(diurutkan berdasarkan nama)"

    def build_controls(self, parent) -> None:
        self.add_picker(parent, "Format", "anim_format", ["AVIF", "WebP"])
        self.add_slider(parent, "Delay per frame", "anim_duration", 0.1, 3.0, 29, "{:.1f} detik")

    def handle_files(self, files) -> None:
        if len(files) < 2:
            self.reject("Minimal 2 foto untuk dibuat animasi")
            return
        s = self.win.settings
        fmt = s.get("anim_format")
        ms = int(round(float(s.get("anim_duration")) * 1000))
        ow = self.overwrite
        self.submit(f"Rakit animasi {fmt} dari {len(files)} foto ({ms} ms/frame)",
                    lambda ctx: imaging.build_animation(files, ms, fmt, ctx.progress, ow))
