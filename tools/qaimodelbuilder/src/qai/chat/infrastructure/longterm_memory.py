# ---------------------------------------------------------------------
# Copyright (c) 2026 Qualcomm Technologies, Inc. and/or its subsidiaries.
# SPDX-License-Identifier: BSD-3-Clause
# ---------------------------------------------------------------------

"""System-level long-term memory loader (filesystem-backed).

A **system-level** infrastructure component that reads the four canonical
memory files living under the repository root's ``memory/`` directory and
assembles them into a single ``<longterm_memory>`` block which is injected
into the system prompt of *every* LLM turn:

* ``id.md``     — agent identity
* ``dna.md``    — behavioural guidelines / personality genes
* ``soul.md``   — mission & vision
* ``memory.md`` — accumulated cross-session knowledge

Unlike the per-query ``<past_experiences>`` recall (see
:mod:`qai.chat.application.use_cases.memory`), long-term memory is
**unconditional and query-independent**: it is loaded on every turn so the
agent carries a stable identity / value system across all conversations.

The loader is intentionally **stateless**: every call re-reads the files
from disk so that edits made between turns (by the user or by the agent
itself) are picked up immediately without a restart.

Resolution order for the ``memory/`` directory:

1. ``$QAI_MEMORY_DIR`` environment variable (explicit override).
2. ``<repo_root>/memory`` where *repo_root* is derived from this source
   file's location (``src/qai/chat/infrastructure`` → 6 levels up).
3. ``Path.cwd() / "memory"`` as a last resort.

Only files that exist **and** are non-empty after stripping are included;
missing files are silently skipped (best-effort).
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from qai.platform.logging import get_logger

_log = get_logger(__name__)

__all__ = [
    "DEFAULT_MAX_CHARS",
    "LONGTERM_MEMORY_EXTRA_KEY",
    "MEMORY_FILES",
    "inject_longterm_memory",
    "load_longterm_memory",
]

#: The four canonical memory file names, in injection order.
MEMORY_FILES: tuple[str, ...] = ("id.md", "dna.md", "soul.md", "memory.md")

#: XML tag names used per-file inside the assembled block.
_SECTION_TAGS: dict[str, str] = {
    "id.md": "identity",
    "dna.md": "dna",
    "soul.md": "soul",
    "memory.md": "memory",
}

#: Maximum characters for the entire assembled block (safety cap).
DEFAULT_MAX_CHARS: int = 8000

#: ``extra`` key carrying the assembled long-term memory block. This is a
#: cross-layer convention: published here by the streaming use case and read
#: back by the system-prompt builder via the same literal key (mirrors the
#: ``memory_context`` / ``workspace_context_files`` pattern).
LONGTERM_MEMORY_EXTRA_KEY: str = "longterm_memory"


def _resolve_memory_dir() -> Path:
    """Return the ``memory/`` directory path (best-effort)."""
    # 1. Explicit env override.
    env_dir = os.environ.get("QAI_MEMORY_DIR")
    if env_dir:
        return Path(env_dir)

    # 2. Derive from this source file:
    #    <repo>/tools/qaimodelbuilder/src/qai/chat/infrastructure/longterm_memory.py
    #    → repo root is 6 parents up.
    repo_root = Path(__file__).resolve().parents[6]
    candidate = repo_root / "memory"
    if candidate.is_dir():
        return candidate

    # 3. Fall back to CWD.
    return Path.cwd() / "memory"


def load_longterm_memory(
    *,
    memory_dir: Path | str | None = None,
    max_chars: int = DEFAULT_MAX_CHARS,
) -> str:
    """Read the four memory files and return an assembled XML block.

    Returns an empty string when the directory does not exist or all
    files are missing / empty — callers can treat that as "no memory".
    """
    base = Path(memory_dir) if memory_dir else _resolve_memory_dir()
    if not base.is_dir():
        _log.debug(
            "chat.longterm_memory_dir_not_found",
            path=str(base),
        )
        return ""

    sections: list[str] = []
    total = 0
    for fname in MEMORY_FILES:
        fpath = base / fname
        if not fpath.is_file():
            continue
        try:
            text = fpath.read_text(encoding="utf-8").strip()
        except Exception as exc:  # noqa: BLE001 — best-effort
            _log.warning(
                "chat.longterm_memory_read_failed",
                file=fname,
                error=str(exc),
            )
            continue
        if not text:
            continue
        tag = _SECTION_TAGS.get(fname, fname.replace(".", "_"))
        section = f"<{tag}>\n{text}\n</{tag}>"
        if total + len(section) > max_chars:
            _log.warning(
                "chat.longterm_memory_truncated",
                file=fname,
                max_chars=max_chars,
            )
            break
        sections.append(section)
        total += len(section)

    if not sections:
        return ""

    block = "\n".join(sections)
    _log.debug(
        "chat.longterm_memory_loaded",
        files=len(sections),
        chars=len(block),
    )
    return block


def inject_longterm_memory(
    extra: dict[str, Any],
    *,
    memory_dir: Path | str | None = None,
    max_chars: int = DEFAULT_MAX_CHARS,
) -> None:
    """Populate ``extra["longterm_memory"]`` if not already present.

    Designed to be called from the streaming use case right next to
    ``_inject_memory_context``.  No-op when the key is already set
    (allows test / caller override) or when no memory files are found.
    """
    if LONGTERM_MEMORY_EXTRA_KEY in extra:
        return
    block = load_longterm_memory(memory_dir=memory_dir, max_chars=max_chars)
    if block:
        extra[LONGTERM_MEMORY_EXTRA_KEY] = block
