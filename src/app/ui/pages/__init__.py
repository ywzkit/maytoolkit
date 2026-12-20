"""Registry halaman. PAGES = menu utama di bagian atas sidebar, BOTTOM_PAGES = menu di paling bawah (urutan = urutan tampil).
Tambah halaman baru cukup di sini."""
from .about import AboutPage
from .anim import AnimPage
from .avif import AvifPage
from .bgm import BgmPage
from .combo import ComboPage
from .merge import MergePage
from .settings import SettingsPage
from .speed import SpeedPage

PAGES = [
    ("avif", "AVIF Converter", AvifPage),
    ("anim", "Animasi", AnimPage),
    ("merge", "Gabung Video", MergePage),
    ("speed", "Percepat Video", SpeedPage),
    ("bgm", "Tambah BGM", BgmPage),
    ("combo", "Combo", ComboPage),
]

# Menu di paling bawah sidebar (urutan atas -> bawah)
BOTTOM_PAGES = [
    ("settings", "Pengaturan", SettingsPage),
    ("about", "Tentang", AboutPage),
]
