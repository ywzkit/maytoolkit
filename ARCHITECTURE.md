# ARCHITECTURE

Dokumen ini ditulis agar AI agent / developer lain bisa cepat paham. Baca ini dulu sebelum mengubah kode.

**MayToolkit** = alat utilitas harian (gambar + video) di atas starter ini: AVIF Converter, Animasi (AVIF/WebP), Gabung Video, Percepat Video, Tambah BGM, Combo (Percepat + BGM). Semua halaman alat memakai pola yang sama: drop file -> langsung diproses -> hasil di folder yang sama dengan input.

## Stack
Python >= 3.11, uv, customtkinter (UI), pystray + Pillow (tray & gambar), tkinterdnd2 (drag & drop), PyInstaller (build). **FFmpeg/FFprobe** dipakai lewat subprocess (tidak dibundle, lihat `core/ffmpeg.py`).
Dependency lain: pillow-avif-plugin (AVIF, auto-register di `main.py`). pywebview terpasang tapi belum dipakai.

## Struktur folder
```
main.py                  entry point (tambah src/ ke sys.path lalu panggil app.main.run)
build.py                 build exe + zip (PyInstaller)
pyproject.toml           dependency & versi
assets/                  icon.ico, icon.png (ikut dibundle ke exe)
scripts/                 make_icon.py, bump_version.py, rename_app.py
src/app/
  meta.py                APP_NAME, APP_VERSION, APP_ID  <- satu-satunya sumber nama & versi
  paths.py               SEMUA path (BASE_DIR, DATA_DIR, ASSETS_DIR, ...)
  main.py                alur start
  core/                  logika tanpa UI:
    logger, settings, single_instance, errors, tray
    worker.py            run_in_background + JobQueue (antrean job satu-per-satu)
    media.py             daftar ekstensi, urutan natural, nama output (sibling/unique_path)
    imaging.py           konversi AVIF, rakit animasi AVIF/WebP (Pillow)
    ffmpeg.py            cari ffmpeg/ffprobe, probe durasi, run() dengan log + progress
    video.py             gabung, percepat, tambah BGM, combo (susun perintah FFmpeg)
  ui/
    app_window.py        window utama (sidebar, toast, tray, simpan posisi window)
    pages/               satu file = satu halaman; registry di pages/__init__.py (PAGES)
      tool_base.py       ToolPage: dasar halaman alat (kontrol + dropzone + progress + log + antrean job)
      avif.py anim.py merge.py speed.py bgm.py combo.py   halaman alat
      settings.py about.py                                halaman bawaan starter
    widgets/             komponen UI reusable: toast, dropzone (DnD + klik untuk pilih file), log_panel, music_picker
```

## Aturan penting
1. **Nama & versi hanya di `meta.py`** (diubah lewat script). `pyproject.toml` disinkronkan oleh `bump_version.py`.
2. **Path hanya dari `paths.py`.** Saat frozen: `BASE_DIR` = folder exe, `RESOURCE_DIR` = `<APP_ID>_System`. Saat dev: root proyek.
3. **Semua data yang disimpan masuk `<APP_ID>_Data/`** (`settings.json`, `logs/`, dan data aplikasi turunan). Jangan tulis ke tempat lain.
4. **UI hanya disentuh dari thread UI.** Dari thread lain gunakan `window.run_on_ui(fn)`. Tugas berat: `core.worker.run_in_background(fn, window.run_on_ui, on_done, on_error)`.
5. **Halaman baru**: halaman biasa -> turunkan `BasePage`, isi `build()`. **Halaman alat (drop file -> proses)** -> turunkan `ToolPage` (salin `pages/speed.py` sebagai contoh): isi `extensions`, `drop_text`, `build_controls()` (opsional), `handle_files(files)`; kirim kerja lewat `self.submit(judul, job)`. Daftarkan di `PAGES` (menu atas) atau `BOTTOM_PAGES` (menu paling bawah sidebar, dipakai Pengaturan & Tentang). Halaman punya akses `self.win` (settings, `toast()`, `run_on_ui()`).
5a. **Output alat selalu sejajar dengan file input.** Nama dibuat lewat `core.media.sibling()` / `final_path()` dengan parameter `overwrite` (dari settings `overwrite_output`, dibaca halaman lewat `self.overwrite` saat file di-drop): True = timpa hasil lama, False = `_1`, `_2`. File input tidak pernah ditimpa (`protect`). Tulis hasil ke `temp_path()` lalu `commit()` (ganti atomik) agar hasil lama utuh bila proses gagal. Jangan menulis hasil ke folder lain.
5b. **BGM dipilih per halaman**: `MusicPicker` dengan key settings sendiri (`bgm_path` untuk Tambah BGM, `combo_bgm_path` untuk Combo). Jangan membagi state musik antar halaman.
5c. **Logika alat ada di `core/`** (`imaging.py`, `video.py`), halaman hanya membaca settings -> memanggil core. Panggilan ffmpeg harus lewat `core.ffmpeg.run()` (sembunyikan console di exe windowed, parse progress, buang sisa output bila gagal).
6. **Pengaturan baru**: tambah key di `DEFAULTS` pada `core/settings.py`, baca/tulis lewat `settings.get/set`.
7. Error tak tertangani otomatis masuk log (`Data/logs/app.log`) dan tampil di dialog.

## Alur start (`app/main.py`)
`ensure_dirs` -> `setup_logging` -> `SingleInstance.acquire` (jika gagal, instance lama disuruh tampil lalu keluar) -> `AppWindow(Settings)` -> pasang handler error global -> `mainloop`.

## Tray & lifecycle
Tray berjalan di thread sendiri (`run_detached`); callback-nya dilempar ke UI lewat `run_on_ui`. Tombol X: jika `close_to_tray` aktif dan tray hidup, window disembunyikan; selain itu keluar. Menu tray "Keluar" memanggil `quit_app`. Posisi window & status maximized disimpan ke settings saat ditutup.

## Build (`build.py`)
PyInstaller onedir, windowed, `--contents-directory <APP_ID>_System` (menggantikan `_internal`), icon dari `assets/icon.ico`, `assets/` dibundle via `--add-data`.
Setelah build, folder `dist/<APP_ID>` di-rename ke `dist/<APP_NAME>`, lalu di-zip menjadi `dist/<APP_NAME> <VERSI>.zip` dengan root folder `<APP_NAME>` (tanpa versi).
Bila aplikasi turunan memakai library lain yang butuh hidden import, tambahkan di `build.py`.

**FFmpeg tidak dibundle.** `core/ffmpeg.py` mencari `ffmpeg(.exe)`/`ffprobe(.exe)` di folder exe (`BASE_DIR`) dulu, baru di PATH. Cara paling mudah untuk distribusi: taruh `ffmpeg.exe` + `ffprobe.exe` di sebelah `MayToolkit.exe`. Halaman Tentang menampilkan lokasi yang terdeteksi.

## Alur kerja perubahan
Setiap perubahan: (1) kerjakan, (2) catat di `CHANGELOG.md`, (3) `scripts/bump_version.py`, (4) perbarui dokumen ini jika arsitektur berubah.

## Tray & window
Klik kiri ikon tray (menu item default) memanggil `AppWindow.toggle_window()`: window tersembunyi/minimize -> `show_window()`, sedang tampil -> `hide_window()` (simpan posisi lalu `withdraw`). Tombol X dengan `close_to_tray` juga memakai `hide_window()`. Callback tray berjalan di thread pystray, jadi selalu lewat `run_on_ui`.

## BGM
`add_bgm` dan `combo_speed_bgm` me-loop BGM dengan `-stream_loop -1` agar mengikuti durasi video. Jangan menggabungkan `-stream_loop -1` dengan `-shortest` di dalam filter graph (FFmpeg 6 error palsu "No space left on device"); untuk video tanpa audio, BGM dipotong dengan `atrim`.

## Icon
`uv run python scripts/make_icon.py` membuat ulang `assets/icon.ico` & `icon.png`. Boleh diganti file lain dengan nama yang sama.

## Drag & drop
`AppWindow` mewarisi `TkinterDnD.DnDWrapper` dan memanggil `TkinterDnD._require(self)` di awal; hasilnya di `win.dnd_ok`. `DropZone` mendaftar `DND_FILES` bila `dnd_ok`, dan **selalu** bisa diklik untuk membuka dialog pilih file. Daftar path diurai dengan `tk.splitlist` (aman untuk spasi).

## Catatan
- Window memakai frame native (frameless Tkinter rawan bug di Windows), bukan custom titlebar.
- Tray butuh `assets/icon.png`; kalau gagal dibuat, aplikasi tetap jalan dan tombol X langsung keluar.
