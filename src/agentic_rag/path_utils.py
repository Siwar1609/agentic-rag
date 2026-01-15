from __future__ import annotations

import os
import re


_DRIVE_MOUNT_RE = re.compile(r"^/([a-zA-Z])/(.*)$")


def _coerce_windowsish(path: str) -> str:
    """Accept `/d/foo` as `D:\\foo` on Windows.

    This makes it easier to work with Git Bash / WSL-like path inputs.
    """

    p = (path or "").strip()
    if not p:
        return p

    m = _DRIVE_MOUNT_RE.match(p)
    if m:
        drive = m.group(1).upper()
        rest = m.group(2)
        # Convert to a Windows drive path so os.path.* behaves as expected.
        return f"{drive}:{os.sep}{rest.replace('/', os.sep)}"

    return p


def safe_abs_native(path: str) -> str:
    """Absolute path for local filesystem operations (OS-native separators)."""

    p = _coerce_windowsish(path)
    return os.path.abspath(os.path.normpath(p))


def safe_abs_standard(path: str) -> str:
    """Absolute path with forward slashes (standardized output format).

    Examples on Windows:
    - `D:\\AgenticRAG\\data\\docs` -> `D:/AgenticRAG/data/docs`
    - `D:/AgenticRAG/data/docs`      -> `D:/AgenticRAG/data/docs`
    - `/d/AgenticRAG/data/docs`      -> `D:/AgenticRAG/data/docs`
    """

    native = safe_abs_native(path)
    # UNC paths become //server/share/... which is fine as a standard form.
    return native.replace("\\", "/")
