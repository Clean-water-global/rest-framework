# Copyright 2025 ACSONE SA/NV
# License LGPL-3.0 or later (http://www.gnu.org/licenses/LGPL).
import queue
import threading
from collections import defaultdict
from collections.abc import Generator
from contextlib import contextmanager

from odoo.api import Environment

from fastapi import FastAPI


class FastApiAppPool:
    """Pool of FastAPI apps.

    This class manages a pool of FastAPI apps. The pool is organized by database name
    and root path. Each pool is a queue of FastAPI apps.

    The pool is used to reuse FastAPI apps across multiple requests. This is useful
    to avoid the overhead of creating a new FastAPI app for each request. The pool
    ensures that only one request at a time uses an app.

    The proper way to use the pool is to use the get_app method as a context manager.
    This ensures that the app is returned to the pool after the context manager exits.
    The get_app method is designed to ensure that the app made available to the
    caller is unique and not used by another caller at the same time.

    .. code-block:: python

        with fastapi_app_pool.get_app(env=request.env, root_path=root_path) as app:
            # use the app

    A per-database ORM cache marker expires whenever an endpoint is updated.
    A checked-out app is returned only to the queue it came from. If a change
    invalidates that queue during the request, the old app is discarded.
    """

    def __init__(self):
        self._queue_by_db_by_root_path: dict[str, dict[str, queue.Queue[FastAPI]]] = (
            defaultdict(lambda: defaultdict(queue.Queue))
        )
        self._markers = {}
        self._lock = threading.Lock()

    @contextmanager
    def get_app(
        self, env: Environment, root_path: str
    ) -> Generator[FastAPI, None, None]:
        db_name = env.cr.dbname
        endpoint = env["fastapi.endpoint"].sudo()
        marker = endpoint._app_pool_marker()
        with self._lock:
            if self._markers.get(db_name) is not marker:
                self._queue_by_db_by_root_path.pop(db_name, None)
                self._markers[db_name] = marker
            pool = self._queue_by_db_by_root_path[db_name][root_path]
        try:
            app = pool.get_nowait()
        except queue.Empty:
            app = endpoint.get_app(root_path)
        try:
            yield app
        finally:
            pool.put(app)

    def invalidate(self, env: Environment, root_path: str | None = None) -> None:
        with self._lock:
            db_name = env.cr.dbname
            if root_path:
                self._queue_by_db_by_root_path[db_name].pop(root_path, None)
            else:
                self._queue_by_db_by_root_path.pop(db_name, None)
                self._markers.pop(db_name, None)
