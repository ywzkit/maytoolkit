# CHANGELOG

Format: versi terbaru di atas. Setiap perubahan wajib dicatat di sini dan versi dinaikkan (`scripts/bump_version.py`).

## 0.4.0
- Opsi baru di Pengaturan: **"Timpa hasil lama yang namanya sama"** (default AKTIF) -> memproses file yang sama lagi tidak membuat duplikat `_1`, `_2`. Bila dimatikan, perilaku lama (penomoran) dipakai.
- Pengaman: hasil ditulis ke file sementara (`*.partial.*`) lalu menggantikan yang lama hanya bila sukses, jadi hasil lama tetap utuh bila proses gagal. File input tidak pernah ikut tertimpa. Bila hasil lama sedang dibuka program lain (mis. player), muncul pesan jelas.

## 0.3.0
- Tambah BGM & Combo: durasi hasil mengikuti durasi video. BGM di-loop bila lebih pendek, dipotong bila lebih panjang (sebelumnya video ikut terpotong mengikuti musik).
- Icon baru (kartu foto + badge play, gradasi biru-ungu); `scripts/make_icon.py` kini membuat icon ini dan bisa dijalankan ulang.
- Menu Pengaturan & Tentang dipindah ke paling bawah sidebar (registry `BOTTOM_PAGES` di `pages/__init__.py`).
- Tray: klik kiri ikon = tampilkan/sembunyikan window (sebelumnya hanya menampilkan). Klik saat window di-minimize = tampilkan.

## 0.2.0
- Migrasi dua aplikasi lama (Blog Toolkit + Video Toolkit Pro) menjadi satu aplikasi **MayToolkit** di atas starter.
- Halaman: AVIF Converter, Animasi (AVIF/WebP), Gabung Video, Percepat Video, Tambah BGM, Combo (Percepat + BGM).
- Drag & drop (tkinterdnd2) di semua halaman: file yang di-drop langsung diproses; klik dropzone = pilih file lewat dialog.
- Hasil selalu disimpan sejajar dengan file input dan tidak menimpa file lama (`_1`, `_2`, ...).
- BGM dipilih di halaman masing-masing (Tambah BGM dan Combo punya musik sendiri, tidak saling bergantung); pilihan diingat.
- Pekerjaan per halaman diantre (`JobQueue`); drop banyak video = diproses satu per satu. Progress bar dari durasi FFmpeg asli.
- FFmpeg dicari di folder exe lalu PATH; tanpa jendela console; video tanpa audio ditangani; sisa output dibuang bila gagal.
- Perubahan dari app lama: urutan file natural (img2 < img10), orientasi EXIF dihormati, AVIF tanpa alpha disimpan RGB, output Gabung memakai ekstensi file pertama, output Combo selalu .mp4 dan Tambah BGM untuk .webm jadi .mkv (AAC tidak muat di webm), `atempo` dirantai untuk FFmpeg lama.
- Perbaikan bug starter: `core/worker.run_in_background` -> callback `on_error` tidak pernah jalan (`NameError`, variabel `e` dihapus Python di akhir blok except).
- Hapus halaman contoh Beranda; tema default Dark (seperti aplikasi lama).

## 0.1.0
- Versi awal starter: customtkinter, sidebar + halaman, tray, single instance, toast, simpan posisi window, tema, worker, error handler global.
- Build exe + zip dengan struktur `Nama.exe`, `Nama_Data/`, `Nama_System/`.
- Script: `make_icon.py`, `bump_version.py`, `rename_app.py`.
