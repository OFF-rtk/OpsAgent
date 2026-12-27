"""Stands between the API and the test database, and can go silent like a frozen server."""

import socket
import threading
import time
from collections.abc import Callable

from sqlalchemy import make_url


class SlowDatabase:
    """Accepts every connection. While frozen it passes nothing on: connected, and never an answer."""

    def __init__(self, database_url: str):
        url = make_url(database_url)
        self._server = (url.host or "127.0.0.1", url.port or 5432)
        self._running = threading.Event()
        self._running.set()
        self.delay = 0.0  # seconds before each answer of the database is passed on
        self._sockets: list[socket.socket] = []
        self._listener = socket.create_server(("127.0.0.1", 0))
        self.url = url.set(port=self._listener.getsockname()[1]).render_as_string(hide_password=False)
        threading.Thread(target=self._accept, daemon=True).start()

    def freeze(self) -> None:
        self._running.clear()

    def thaw(self) -> None:
        self._running.set()

    def close(self) -> None:
        for one in [self._listener, *self._sockets]:
            try:
                one.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
            one.close()
        self._running.set()

    def _accept(self) -> None:
        while True:
            try:
                client, _ = self._listener.accept()
            except OSError:
                return
            server = socket.create_connection(self._server)
            self._sockets += [client, server]
            threading.Thread(target=self._pass_on, args=(client, server, lambda: 0.0), daemon=True).start()
            threading.Thread(target=self._pass_on, args=(server, client, lambda: self.delay), daemon=True).start()

    def _pass_on(self, source: socket.socket, target: socket.socket, delay: Callable[[], float]) -> None:
        try:
            while data := source.recv(65536):
                self._running.wait()
                time.sleep(delay())
                target.sendall(data)
            target.shutdown(socket.SHUT_WR)
        except OSError:
            pass
