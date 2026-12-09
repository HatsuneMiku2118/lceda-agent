from contextlib import contextmanager

from .envelope import BackendError


@contextmanager
def session(backend, path=None, headless=False):
    session_id = backend.open_project(path=path, headless=headless)
    if not session_id:
        raise BackendError({"code": "NO_SESSION", "message": "open 未返回 sessionId"})
    try:
        yield session_id
    finally:
        try:
            backend.session_close(session_id, destroy=True)
        except Exception:
            pass
