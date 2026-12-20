"""Menjalankan FFmpeg/FFprobe: cari binary, probe durasi, jalankan sambil melaporkan log & progress."""
import re
import shutil
import subprocess
import sys
from collections import deque
from pathlib import Path
from typing import Callable

from ..paths import BASE_DIR
from .logger import get_logger

log = get_logger(__name__)

_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)  # cegah jendela console berkedip di exe windowed
_TIME_RE = re.compile(r"time=(\d+):(\d+):(\d+(?:\.\d+)?)")


class FFmpegError(Exception):
    pass


class FFmpegNotFound(FFmpegError):
    def __init__(self) -> None:
        super().__init__("FFmpeg tidak ditemukan. Taruh ffmpeg.exe (dan ffprobe.exe) di folder yang sama "
                         "dengan aplikasi, atau pasang FFmpeg dan tambahkan ke PATH.")


def _find(name: str) -> str | None:
    exe = f"{name}.exe" if sys.platform == "win32" else name
    local = BASE_DIR / exe              # prioritas: di sebelah exe aplikasi
    if local.is_file():
        return str(local)
    return shutil.which(name)           # lalu PATH sistem


def ffmpeg_path() -> str | None:
    return _find("ffmpeg")


def ffprobe_path() -> str | None:
    return _find("ffprobe")


def _probe(args: list[str]) -> str | None:
    exe = ffprobe_path()
    if not exe:
        return None
    try:
        r = subprocess.run([exe, "-v", "error", *args], capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=30, stdin=subprocess.DEVNULL, creationflags=_NO_WINDOW)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return r.stdout.strip() if r.returncode == 0 else None


def probe_duration(path: Path) -> float | None:
    out = _probe(["-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(path)])
    try:
        return float(out) if out else None
    except ValueError:
        return None


def has_audio(path: Path) -> bool:
    out = _probe(["-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", str(path)])
    return True if out is None else bool(out)   # ffprobe tidak ada -> anggap ada audio


def run(args: list, *, total: float | None = None,
        on_line: Callable[[str], None] | None = None,
        on_progress: Callable[[float], None] | None = None) -> None:
    """Jalankan ffmpeg (blocking, panggil dari thread latar).

    total      = perkiraan durasi hasil (detik) untuk menghitung progress; None -> progress tidak dilaporkan.
    on_line    = tiap baris log ffmpeg (selain baris statistik).
    on_progress= pecahan 0..0.99.
    """
    exe = ffmpeg_path()
    if not exe:
        raise FFmpegNotFound()
    cmd = [exe, "-hide_banner", "-nostdin", "-y", *map(str, args)]
    log.info("FFmpeg: %s", cmd)
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                            text=True, encoding="utf-8", errors="replace", creationflags=_NO_WINDOW)
    tail: deque[str] = deque(maxlen=5)
    assert proc.stdout is not None
    for raw in proc.stdout:
        line = raw.strip()
        if not line:
            continue
        m = _TIME_RE.search(line)
        if m and "bitrate=" in line:   # baris statistik: dipakai untuk progress, tidak dimasukkan ke log
            if total and on_progress:
                sec = int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3])
                on_progress(min(sec / total, 0.99))
            continue
        tail.append(line)
        if on_line:
            on_line(line)
    code = proc.wait()
    if code != 0:
        raise FFmpegError(f"FFmpeg gagal (kode {code}): " + " | ".join(tail))
