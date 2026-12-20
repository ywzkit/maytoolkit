from ...core import imaging
from ...core.media import IMAGE_EXT
from .tool_base import ToolPage


class AvifPage(ToolPage):
    title = "AVIF Converter"
    accent = "#3abff8"
    extensions = IMAGE_EXT
    drop_text = "📂 DROP FOTO DI SINI\n(JPG, PNG, WEBP, BMP — banyak file sekaligus boleh)"

    def build_controls(self, parent) -> None:
        self.add_slider(parent, "Kualitas", "avif_quality", 1, 100, 99, "{:.0f}%")

    def handle_files(self, files) -> None:
        q = int(float(self.win.settings.get("avif_quality")))
        ow = self.overwrite
        self.submit(f"Konversi {len(files)} gambar ke AVIF (kualitas {q}%)", lambda ctx: self._job(ctx, files, q, ow))

    @staticmethod
    def _job(ctx, files, quality, overwrite):
        ok = 0
        for i, src in enumerate(files, 1):
            try:
                out = imaging.convert_to_avif(src, quality, overwrite)
                ok += 1
                ctx.log(f"{src.name} → {out.name}")
            except Exception as e:  # noqa: BLE001
                ctx.log(f"GAGAL {src.name}: {e}")
            ctx.progress(i / len(files))
        if not ok:
            raise RuntimeError("Semua file gagal dikonversi")
        return f"{ok}/{len(files)} gambar dikonversi (disimpan di folder yang sama dengan file asli)"
