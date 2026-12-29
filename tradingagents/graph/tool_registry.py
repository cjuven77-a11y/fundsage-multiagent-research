"""Unified tool registry: registration, timeout, retry, result truncation.

The upstream graph builds ``ToolNode``s inline with no shared controls. This
registry wraps every tool once so a single place owns the three production
concerns the design calls out:

* **timeout** — a tool that hangs (rate-limit / dead upstream) cannot stall the
  whole run; it raises ``TimeoutError`` instead.
* **retry**  — transient failures are retried ``max_retries`` times.
* **truncation** — an oversized tool result (news, filings) is cut to
  ``max_result_chars`` before it reaches the LLM context.

Each registered tool can override the registry defaults, so a slow but cheap
tool can be tuned independently. The wrapper rebuilds a ``StructuredTool`` with
the original ``name``/``description``/``args_schema``, so the LLM sees the same
contract.
"""

from __future__ import annotations

import functools
import logging
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FuturesTimeout

from langchain_core.tools import BaseTool, StructuredTool
from langgraph.prebuilt import ToolNode

logger = logging.getLogger(__name__)

DEFAULT_MAX_RESULT_CHARS = 20_000


def _truncate(result, max_chars: int | None):
    """Cut a tool result to ``max_chars`` characters; non-str becomes str first."""
    if max_chars is None:
        return result
    text = result if isinstance(result, str) else str(result)
    if len(text) <= max_chars:
        return result
    return text[:max_chars] + "…(结果已截断)"


def _call_with_timeout(func, args, kwargs, timeout: float | None):
    if not timeout:
        return func(*args, **kwargs)
    # Windows has no signal.alarm, so run in a worker thread and abandon it on
    # timeout (the thread is not hard-killed, but its result is discarded).
    with ThreadPoolExecutor(max_workers=1) as executor:
        future = executor.submit(func, *args, **kwargs)
        try:
            return future.result(timeout=timeout)
        except FuturesTimeout as exc:
            name = getattr(func, "__name__", str(func))
            raise TimeoutError(f"工具 {name} 调用超时（>{timeout}s）") from exc


class ToolRegistry:
    """Registers and wraps tools with timeout / retry / truncation controls."""

    def __init__(
        self,
        timeout_seconds: float | None = None,
        max_retries: int = 1,
        max_result_chars: int | None = DEFAULT_MAX_RESULT_CHARS,
    ):
        self.timeout_seconds = timeout_seconds
        self.max_retries = max_retries
        self.max_result_chars = max_result_chars
        self._tools: dict[str, StructuredTool] = {}

    def register(
        self,
        tool: BaseTool,
        timeout: float | None = None,
        retries: int | None = None,
        max_chars: int | None = None,
    ) -> ToolRegistry:
        self._tools[tool.name] = self._wrap(
            tool,
            timeout if timeout is not None else self.timeout_seconds,
            retries if retries is not None else self.max_retries,
            max_chars if max_chars is not None else self.max_result_chars,
        )
        return self

    def register_many(self, tools, **overrides) -> ToolRegistry:
        for tool in tools:
            self.register(tool, **overrides)
        return self

    def get(self, name: str) -> StructuredTool:
        return self._tools[name]

    def tool_node(self, names: list[str]) -> ToolNode:
        return ToolNode([self._tools[n] for n in names])

    @property
    def tool_names(self) -> list[str]:
        return list(self._tools)

    def _wrap(
        self,
        tool: BaseTool,
        timeout: float | None,
        retries: int,
        max_chars: int | None,
    ) -> StructuredTool:
        if not isinstance(tool, BaseTool):
            raise TypeError(f"tool 必须是 BaseTool，得到 {type(tool)}")
        original = getattr(tool, "func", None)
        if original is None:
            # No callable func to wrap (e.g. a bare callable object); use it as-is.
            return tool  # type: ignore[return-value]
        schema = tool.args_schema

        @functools.wraps(original)
        def wrapped(*args, **kwargs):
            attempts = max(0, retries) + 1
            last_err: Exception | None = None
            for attempt in range(attempts):
                try:
                    result = _call_with_timeout(original, args, kwargs, timeout)
                    return _truncate(result, max_chars)
                except Exception as exc:  # noqa: BLE001 - retry is the whole point
                    last_err = exc
                    logger.warning(
                        "工具 %s 第 %d/%d 次调用失败: %s", tool.name, attempt + 1, attempts, exc
                    )
            assert last_err is not None
            raise last_err

        return StructuredTool.from_function(
            func=wrapped,
            name=tool.name,
            description=tool.description or f"Tool {tool.name}",
            args_schema=schema,
        )
