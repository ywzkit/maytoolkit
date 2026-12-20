"""Jalankan pekerjaan berat di thread lain tanpa membekukan UI."""
import threading
from collections import deque
from typing import Any, Callable

from .logger import get_logger

log = get_logger(__name__)


def run_in_background(
    fn: Callable[[], Any],
    ui: Callable[[Callable[[], None]], None],
    on_done: Callable[[Any], None] | None = None,
    on_error: Callable[[Exception], None] | None = None,
) -> None:
    """`ui` = AppWindow.run_on_ui. Callback on_done/on_error dijamin jalan di thread UI."""

    def target() -> None:
        try:
            result = fn()
        except Exception as e:  # noqa: BLE001
            log.exception("Background task gagal")
            if on_error:
                ui(lambda err=e: on_error(err))  # `e` dihapus Python di akhir blok except -> harus di-bind lewat default arg
        else:
            if on_done:
                ui(lambda: on_done(result))

    threading.Thread(target=target, daemon=True).start()


class JobQueue:
    """Antrean job berurutan (satu per satu). Semua method & callback dipakai dari thread UI.

    `ui` = AppWindow.run_on_ui. Job (fungsi tanpa argumen) berjalan di thread latar lewat run_in_background.
    """

    def __init__(self, ui: Callable[[Callable[[], None]], None], *,
                 on_start: Callable[[str], None] | None = None,
                 on_done: Callable[[str, Any], None] | None = None,
                 on_error: Callable[[str, Exception], None] | None = None,
                 on_idle: Callable[[], None] | None = None):
        self._ui = ui
        self._pending: deque[tuple[str, Callable[[], Any]]] = deque()
        self.busy = False
        self.on_start, self.on_done, self.on_error, self.on_idle = on_start, on_done, on_error, on_idle

    def add(self, title: str, fn: Callable[[], Any]) -> int:
        """Tambah job. Return banyaknya job di depannya (0 = langsung jalan)."""
        ahead = len(self._pending) + (1 if self.busy else 0)
        self._pending.append((title, fn))
        self._next()
        return ahead

    def _next(self) -> None:
        if self.busy or not self._pending:
            return
        title, fn = self._pending.popleft()
        self.busy = True
        if self.on_start:
            self.on_start(title)
        run_in_background(fn, self._ui,
                          lambda result: self._finish(title, result, None),
                          lambda error: self._finish(title, None, error))

    def _finish(self, title: str, result: Any, error: Exception | None) -> None:
        self.busy = False
        try:
            if error is not None:
                if self.on_error:
                    self.on_error(title, error)
            elif self.on_done:
                self.on_done(title, result)
        finally:
            if self._pending:
                self._next()
            elif self.on_idle:
                self.on_idle()
