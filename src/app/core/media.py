"""Util file: ekstensi yang didukung, urutan natural, dan nama output.

Aturan output: hasil SELALU disimpan sejajar (satu folder) dengan file input.
  - overwrite=True  : hasil lama dengan nama yang sama ditimpa (tidak ada duplikat _1, _2).
  - overwrite=False : nama bentrok -> ditambah _1, _2, ...
  - File INPUT tidak pernah ditimpa (bila nama hasil sama dengan salah satu input, dipakai nama _1, _2).
  - Hasil ditulis ke file sementara dulu (`temp_path`), baru menggantikan yang lama lewat `commit` -> bila proses
    gagal, hasil lama tetap utuh.
"""
import os
import re
from pathlib import Path

IMAGE_EXT = (".jpg", ".jpeg", ".png", ".webp", ".bmp")   # input konversi AVIF
ANIM_EXT = (".jpg", ".jpeg", ".png", ".webp")            # input animasi
VIDEO_EXT = (".mp4", ".mkv", ".mov", ".avi", ".webm")
AUDIO_EXT = (".mp3", ".wav", ".aac", ".m4a", ".ogg")


def natural_key(path: Path) -> tuple:
    """Urut berdasarkan nama, angka dihitung sebagai angka (img2 < img10), tanpa peduli huruf besar/kecil."""
    parts = re.split(r"(\d+)", path.name.lower())
    return [int(p) if p.isdigit() else p for p in parts], str(path)


def natural_sorted(paths: list[Path]) -> list[Path]:
    return sorted(paths, key=natural_key)


def unique_path(path: Path) -> Path:
    if not path.exists():
        return path
    n = 1
    while True:
        candidate = path.with_name(f"{path.stem}_{n}{path.suffix}")
        if not candidate.exists():
            return candidate
        n += 1


def _same_file(a: Path, b: Path) -> bool:
    try:
        return a.exists() and b.exists() and os.path.samefile(a, b)
    except OSError:
        return False


def final_path(path: Path, overwrite: bool, protect: tuple | list = ()) -> Path:
    """Path hasil akhir. `protect` = file input yang tidak boleh tertimpa."""
    if overwrite and not any(_same_file(path, p) for p in protect):
        return path
    return unique_path(path)


def sibling(src: Path, suffix: str, ext: str | None = None, *, overwrite: bool = False,
            protect: tuple | list = ()) -> Path:
    """Path output sejajar dengan `src`: <nama><suffix><ext>. ext=None -> pakai ekstensi asli."""
    return final_path(src.with_name(f"{src.stem}{suffix}{ext or src.suffix}"), overwrite, [src, *protect])


def temp_path(final: Path) -> Path:
    """File sementara di folder yang sama (ekstensi sama agar FFmpeg/Pillow tahu formatnya)."""
    return final.with_name(f"{final.stem}.partial{final.suffix}")


def commit(tmp: Path, final: Path) -> Path:
    """Pindahkan hasil sementara ke nama akhir (menimpa bila sudah ada)."""
    try:
        os.replace(tmp, final)
    except PermissionError:
        tmp.unlink(missing_ok=True)
        raise RuntimeError(f"Tidak bisa menimpa '{final.name}': file sedang dipakai program lain. "
                           "Tutup dulu (mis. player) lalu coba lagi.") from None
    return final
