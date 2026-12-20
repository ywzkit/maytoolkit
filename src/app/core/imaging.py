"""Operasi gambar (Pillow). Tanpa UI. Output sejajar dengan file input."""
from pathlib import Path
from typing import Callable

from PIL import Image, ImageOps

from .media import commit, final_path, temp_path


def _load(path: Path, force_rgba: bool) -> Image.Image:
    with Image.open(path) as im:
        im = ImageOps.exif_transpose(im)  # foto HP: hormati orientasi EXIF (hasil save tidak membawa EXIF)
        has_alpha = im.mode in ("RGBA", "LA", "PA") or "transparency" in im.info
        return im.convert("RGBA" if (force_rgba or has_alpha) else "RGB")


def convert_to_avif(src: Path, quality: int, overwrite: bool = False) -> Path:
    out = final_path(src.with_suffix(".avif"), overwrite, [src])
    tmp = temp_path(out)
    try:
        _load(src, force_rgba=False).save(tmp, "AVIF", quality=quality)
        return commit(tmp, out)
    except Exception:
        tmp.unlink(missing_ok=True)
        raise


def build_animation(files: list[Path], duration_ms: int, fmt: str,
                    on_progress: Callable[[float], None] | None = None, overwrite: bool = False) -> Path:
    """Gabung gambar jadi animasi AVIF/WebP. Ukuran disamakan dengan gambar pertama."""
    fmt = fmt.upper()
    ext = ".avif" if fmt == "AVIF" else ".webp"
    frames: list[Image.Image] = []
    size = None
    for i, p in enumerate(files, 1):
        img = _load(p, force_rgba=True)
        if size is None:
            size = img.size
        elif img.size != size:
            img = img.resize(size, Image.Resampling.LANCZOS)
        frames.append(img)
        if on_progress:
            on_progress(i / len(files) * 0.8)

    out = final_path(files[0].with_name(f"{files[0].stem}_anim{ext}"), overwrite, files)
    tmp = temp_path(out)
    try:
        frames[0].save(tmp, format=fmt, save_all=True, append_images=frames[1:],
                       duration=duration_ms, loop=0)
        commit(tmp, out)
    except Exception:
        tmp.unlink(missing_ok=True)
        raise
    if on_progress:
        on_progress(1.0)
    return out
