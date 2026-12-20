# MayToolkit

Alat utilitas harian dalam satu aplikasi (Tkinter / customtkinter), dibangun dari starter.
Arsitektur: [ARCHITECTURE.md](ARCHITECTURE.md). Riwayat perubahan: [CHANGELOG.md](CHANGELOG.md).

## Fitur
Semua halaman: **drag & drop file -> langsung diproses**, hasil disimpan **di folder yang sama dengan file input** (bisa diatur di Pengaturan: timpa hasil lama yang namanya sama [default], atau beri nomor `_1`, `_2`). Klik kotak drop untuk memilih file lewat dialog.

| Halaman | Fungsi |
|---|---|
| AVIF Converter | JPG/PNG/WEBP/BMP -> AVIF (slider kualitas), banyak file sekaligus |
| Animasi | Banyak foto (urut nama) -> animasi AVIF/WebP, delay per frame bisa diatur |
| Gabung Video | Gabung 2+ video berurutan tanpa render ulang |
| Percepat Video | 1.5x / 2.0x / 3.0x, video + audio |
| Tambah BGM | Ganti audio video dengan musik pilihan; BGM mengikuti durasi video (di-loop / dipotong), video tidak di-render ulang |
| Combo | Percepat + campur BGM dalam sekali render; BGM mengikuti durasi video |

BGM dipilih **di halaman masing-masing** (Tambah BGM dan Combo punya musik sendiri) dan diingat antar sesi.

## Syarat: FFmpeg
Halaman video butuh FFmpeg. Taruh `ffmpeg.exe` dan `ffprobe.exe` **di folder yang sama dengan `MayToolkit.exe`** (atau di root proyek saat dev), atau pasang FFmpeg dan tambahkan ke PATH. Halaman *Tentang* menunjukkan lokasi yang terdeteksi.

## Menjalankan
```
uv sync
uv run python main.py
```

## Build
```
uv run python build.py
```
Hasil di `dist/`:
```
MayToolkit/
  MayToolkit.exe
  MayToolkit_System/     <- _internal milik PyInstaller (sudah di-rename)
  MayToolkit_Data/       <- dibuat otomatis saat pertama jalan; settings & log tersimpan di sini
MayToolkit <versi>.zip     <- root folder di dalam zip: "MayToolkit" (tanpa versi)
```

## Tray
Klik kiri ikon tray = tampilkan / sembunyikan window. Tombol X menyembunyikan ke tray (bisa dimatikan di Pengaturan).

## Setiap perubahan
Catat di `CHANGELOG.md` dan naikkan versi: `uv run python scripts/bump_version.py patch|minor|major`.
