"""Operasi video (FFmpeg). Tanpa UI. Output SELALU di folder yang sama dengan file input."""
import os
import tempfile
from pathlib import Path
from typing import Callable

from ..paths import DATA_DIR
from . import ffmpeg
from .media import commit, sibling, temp_path

LineCb = Callable[[str], None] | None
ProgressCb = Callable[[float], None] | None


def _atempo(factor: float) -> str:
    """Rantai atempo; satu filter dibatasi maks 2.0 di FFmpeg lama."""
    parts = []
    while factor > 2.0:
        parts.append("atempo=2.0")
        factor /= 2.0
    parts.append(f"atempo={factor:g}")
    return ",".join(parts)


def _run_to(out: Path, tmp: Path, args: list, total: float | None, on_line: LineCb, on_progress: ProgressCb) -> Path:
    """Jalankan ffmpeg yang menulis ke `tmp`; bila sukses pindahkan ke `out` (menimpa bila ada)."""
    try:
        ffmpeg.run(args, total=total, on_line=on_line, on_progress=on_progress)
        commit(tmp, out)
    except Exception:
        tmp.unlink(missing_ok=True)   # buang sisa; hasil lama di `out` (bila ada) tetap utuh
        raise
    if on_progress:
        on_progress(1.0)
    return out


def speed_video(src: Path, factor: float, on_line: LineCb = None, on_progress: ProgressCb = None,
                overwrite: bool = False) -> Path:
    out = sibling(src, f"_{factor:.1f}x", overwrite=overwrite)
    tmp = temp_path(out)
    if ffmpeg.has_audio(src):
        fc = f"[0:v]setpts=PTS/{factor:g}[v];[0:a]{_atempo(factor)}[a]"
        maps = ["-map", "[v]", "-map", "[a]"]
    else:
        fc = f"[0:v]setpts=PTS/{factor:g}[v]"
        maps = ["-map", "[v]"]
    dur = ffmpeg.probe_duration(src)
    args = ["-i", src, "-filter_complex", fc, *maps, tmp]
    return _run_to(out, tmp, args, dur / factor if dur else None, on_line, on_progress)


def add_bgm(src: Path, audio: Path, on_line: LineCb = None, on_progress: ProgressCb = None,
            overwrite: bool = False) -> Path:
    """Ganti audio video dengan BGM (video tidak di-render ulang).
    Durasi hasil = durasi video: BGM di-loop bila lebih pendek, dipotong bila lebih panjang."""
    ext = ".mkv" if src.suffix.lower() == ".webm" else src.suffix   # webm tidak menerima audio AAC
    out = sibling(src, "_with_bgm", ext, overwrite=overwrite, protect=[audio])
    tmp = temp_path(out)
    args = ["-i", src, "-stream_loop", "-1", "-i", audio,          # -stream_loop -1 = ulang BGM tanpa batas
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "copy", "-c:a", "aac", "-shortest", tmp]        # -shortest = berhenti saat video habis
    return _run_to(out, tmp, args, ffmpeg.probe_duration(src), on_line, on_progress)


def combo_speed_bgm(src: Path, audio: Path, factor: float,
                    on_line: LineCb = None, on_progress: ProgressCb = None, overwrite: bool = False) -> Path:
    """Percepat video + campur BGM dalam sekali render. BGM di-loop/dipotong mengikuti durasi hasil."""
    out = sibling(src, f"_combo_{factor:.1f}x", ".mp4", overwrite=overwrite, protect=[audio])
    tmp = temp_path(out)
    video_part = f"[0:v]setpts=PTS/{factor:g}[v]"
    dur = ffmpeg.probe_duration(src)
    loop = ["-stream_loop", "-1"]       # BGM diulang tanpa batas, lalu dipotong sesuai durasi hasil
    extra: list = []
    if ffmpeg.has_audio(src):
        fc = f"{video_part};[0:a]{_atempo(factor)}[sa];[sa][1:a]amix=inputs=2:duration=first[a]"
    elif dur:  # video tanpa suara: BGM saja, dipotong persis sepanjang video hasil
        # (jangan pakai -shortest bersama -stream_loop: FFmpeg 6 error palsu "No space left on device")
        fc = f"{video_part};[1:a]atrim=duration={dur / factor:.3f}[a]"
    else:      # durasi tak terbaca (ffprobe tidak ada): tanpa loop, berhenti di yang terpendek
        fc = f"{video_part};[1:a]anull[a]"
        loop, extra = [], ["-shortest"]
    args = ["-i", src, *loop, "-i", audio, "-filter_complex", fc, "-map", "[v]", "-map", "[a]",
            "-c:v", "libx264", "-c:a", "aac", *extra, tmp]
    return _run_to(out, tmp, args, dur / factor if dur else None, on_line, on_progress)


def merge_videos(files: list[Path], on_line: LineCb = None, on_progress: ProgressCb = None,
                 overwrite: bool = False) -> Path:
    """Gabung video berurutan tanpa render ulang (-c copy). Video harus punya codec/resolusi yang sama."""
    out = sibling(files[0], "_merged", overwrite=overwrite, protect=files)
    tmp = temp_path(out)
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    fd, list_path = tempfile.mkstemp(suffix=".txt", prefix="concat_", dir=DATA_DIR)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            for p in files:
                safe = p.resolve().as_posix().replace("'", "'\\''")
                f.write(f"file '{safe}'\n")
        durs = [ffmpeg.probe_duration(p) for p in files]
        total = sum(durs) if all(durs) else None
        args = ["-f", "concat", "-safe", "0", "-i", list_path, "-c", "copy", tmp]
        return _run_to(out, tmp, args, total, on_line, on_progress)
    finally:
        Path(list_path).unlink(missing_ok=True)
