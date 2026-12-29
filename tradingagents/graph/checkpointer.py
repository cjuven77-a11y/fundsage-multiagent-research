"""LangGraph checkpoint support for resumable analysis runs.

Two backends, selected by ``postgres_uri``:

* **SQLite** (``postgres_uri=None``, default) — per-ticker file under
  ``data_dir/checkpoints``. This is the upstream behaviour and stays the
  fallback when no database is configured.
* **Postgres** (``postgres_uri`` set) — a single shared ``PostgresSaver`` so
  checkpoints are *centralized* and resumable across processes/machines, which
  is the "从按标的的 SQLite 换成 Postgres 集中存储" goal. ``thread_id`` stays
  deterministic, so the same ticker+date resumes the same thread.

Every public function takes an optional ``postgres_uri``; omitted/empty keeps
the legacy SQLite path, so existing callers are unchanged.
"""

from __future__ import annotations

import hashlib
import sqlite3
from collections.abc import Generator
from contextlib import contextmanager
from pathlib import Path

from langgraph.checkpoint.postgres import PostgresSaver
from langgraph.checkpoint.sqlite import SqliteSaver

from tradingagents.dataflows.utils import safe_ticker_component


def _db_path(data_dir: str | Path, ticker: str) -> Path:
    """Return the SQLite checkpoint DB path for a ticker."""
    # Reject ticker values that would escape the checkpoints directory.
    safe = safe_ticker_component(ticker).upper()
    p = Path(data_dir) / "checkpoints"
    p.mkdir(parents=True, exist_ok=True)
    return p / f"{safe}.db"


def thread_id(ticker: str, date: str, signature: str = "") -> str:
    """Deterministic thread ID for a ticker+date pair.

    ``signature`` folds in graph-shape-affecting run choices so a resume under a
    different graph can't reuse this checkpoint (#1089); omitting it keeps the
    legacy ID.
    """
    base = f"{ticker.upper()}:{date}"
    if signature:
        base = f"{base}:{signature}"
    return hashlib.sha256(base.encode()).hexdigest()[:16]


@contextmanager
def _sqlite_checkpointer(data_dir: str | Path, ticker: str) -> Generator[SqliteSaver, None, None]:
    """Yield a SqliteSaver backed by a per-ticker DB."""
    db = _db_path(data_dir, ticker)
    conn = sqlite3.connect(str(db), check_same_thread=False)
    try:
        saver = SqliteSaver(conn)
        saver.setup()
        yield saver
    finally:
        conn.close()


@contextmanager
def _postgres_checkpointer(uri: str) -> Generator[PostgresSaver, None, None]:
    """Yield a PostgresSaver; ``setup`` creates the tables if absent (idempotent)."""
    with PostgresSaver.from_conn_string(uri) as saver:
        saver.setup()
        yield saver


@contextmanager
def get_checkpointer(
    data_dir: str | Path, ticker: str, postgres_uri: str | None = None
) -> Generator:
    """Yield a checkpointer: Postgres when ``postgres_uri`` is set, else SQLite."""
    if postgres_uri:
        with _postgres_checkpointer(postgres_uri) as saver:
            yield saver
    else:
        with _sqlite_checkpointer(data_dir, ticker) as saver:
            yield saver


def has_checkpoint(
    data_dir: str | Path,
    ticker: str,
    date: str,
    signature: str = "",
    postgres_uri: str | None = None,
) -> bool:
    """Check whether a resumable checkpoint exists for ticker+date."""
    return checkpoint_step(data_dir, ticker, date, signature, postgres_uri) is not None


def checkpoint_step(
    data_dir: str | Path,
    ticker: str,
    date: str,
    signature: str = "",
    postgres_uri: str | None = None,
) -> int | None:
    """Return the step number of the latest checkpoint, or None if none exists."""
    tid = thread_id(ticker, date, signature)
    config = {"configurable": {"thread_id": tid}}

    if postgres_uri:
        with get_checkpointer(data_dir, ticker, postgres_uri) as saver:
            cp = saver.get_tuple(config)
            return None if cp is None else cp.metadata.get("step")

    # SQLite: avoid creating an empty DB just by probing for a checkpoint.
    db = _db_path(data_dir, ticker)
    if not db.exists():
        return None
    with get_checkpointer(data_dir, ticker) as saver:
        cp = saver.get_tuple(config)
        if cp is None:
            return None
        return cp.metadata.get("step")


def clear_all_checkpoints(data_dir: str | Path, postgres_uri: str | None = None) -> int:
    """Remove all checkpoints. Returns the number of threads/databases cleared.

    SQLite keeps committed state in ``-wal`` and ``-shm`` files beside the
    database, so deleting only the ``.db`` leaves a cleared checkpoint with data
    still on disk.
    """
    if postgres_uri:
        import psycopg

        cleared = 0
        with psycopg.connect(postgres_uri) as conn, conn.cursor() as cur:
            for table in ("checkpoints", "checkpoint_writes", "checkpoint_blobs"):
                cur.execute(f"SELECT COUNT(*) FROM {table}")
                cleared += cur.fetchone()[0]
                cur.execute(f"DELETE FROM {table}")
            conn.commit()
        return cleared

    cp_dir = Path(data_dir) / "checkpoints"
    if not cp_dir.exists():
        return 0
    dbs = list(cp_dir.glob("*.db"))
    for db in dbs:
        for path in (db, *cp_dir.glob(f"{db.name}-*")):
            path.unlink(missing_ok=True)
    return len(dbs)


def clear_checkpoint(
    data_dir: str | Path,
    ticker: str,
    date: str,
    signature: str = "",
    postgres_uri: str | None = None,
) -> None:
    """Remove checkpoint for a specific ticker+date."""
    tid = thread_id(ticker, date, signature)

    if postgres_uri:
        with get_checkpointer(data_dir, ticker, postgres_uri) as saver:
            saver.delete_thread(tid)
        return

    db = _db_path(data_dir, ticker)
    if not db.exists():
        return
    conn = sqlite3.connect(str(db))
    try:
        for table in ("writes", "checkpoints"):
            conn.execute(f"DELETE FROM {table} WHERE thread_id = ?", (tid,))
        conn.commit()
    except sqlite3.OperationalError:
        pass
    finally:
        conn.close()
