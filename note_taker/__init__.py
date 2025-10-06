"""A batteries-included command line note taking application."""

from .database import APP_DIR, DB_PATH, connect
from .service import NoteNotFoundError, NotesService

__all__ = [
    "APP_DIR",
    "DB_PATH",
    "NotesService",
    "NoteNotFoundError",
    "connect",
    "__version__",
]

__version__ = "1.0.0"
