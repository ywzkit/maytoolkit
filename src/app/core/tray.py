"""Tray icon (pystray). Klik kiri ikon = tampil/sembunyikan window. Callback dipanggil dari thread pystray -> selalu lewatkan ke window.run_on_ui."""
from typing import Callable

import pystray
from PIL import Image

from ..meta import APP_ID, APP_NAME
from ..paths import ICON_PNG
from .logger import get_logger

log = get_logger(__name__)


class Tray:
    def __init__(self, on_toggle: Callable[[], None], on_quit: Callable[[], None]):
        self.on_toggle = on_toggle
        self.on_quit = on_quit
        self.icon: pystray.Icon | None = None

    def start(self) -> bool:
        try:
            image = Image.open(ICON_PNG)
            menu = pystray.Menu(
                pystray.MenuItem("Tampilkan / Sembunyikan", lambda *_: self.on_toggle(), default=True),  # default = klik kiri ikon
                pystray.MenuItem("Keluar", lambda *_: self.on_quit()),
            )
            self.icon = pystray.Icon(APP_ID, image, APP_NAME, menu)
            self.icon.run_detached()
            return True
        except Exception:
            log.exception("Tray gagal dibuat")
            self.icon = None
            return False

    def stop(self) -> None:
        if self.icon:
            self.icon.stop()
            self.icon = None
