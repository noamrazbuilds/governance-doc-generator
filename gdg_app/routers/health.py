import os
import signal
import threading

from fastapi import APIRouter

router = APIRouter(prefix="/api", tags=["health"])


@router.get("/health")
def health_check() -> dict:
    return {"status": "healthy", "version": "0.1.0"}


@router.post("/shutdown")
def shutdown() -> dict:
    """Gracefully shut down the application.

    Sends SIGTERM to the process group after a short delay so the
    HTTP response is returned to the caller first. The startup script's
    trap handles cleanup of all child processes (API + frontend).
    """

    def _kill():
        os.kill(os.getpid(), signal.SIGTERM)

    threading.Timer(0.5, _kill).start()
    return {"status": "shutting_down"}
