"""Harness-level de-duplication for streamed Agent Framework workflow updates.

The OpenAI chat client emits text deltas (append) and then one
``response.output_text.done`` update that repeats the full text with
``merge_mode="replace"``. A collector that appends every update's text
therefore receives each agent's text twice. This module drops that repeated
full-text content so unchanged generated scripts see each text once.
"""

from __future__ import annotations

import sys
from typing import Any

STREAM_EVENT_TYPES = ("intermediate", "output")


class StreamDeduper:
    """Track appended text per author and flag a full-text repeat."""

    def __init__(self) -> None:
        self._text: dict[Any, str] = {}
        self._deltas: dict[Any, int] = {}
        self.dropped = 0
        self.unmatched_replace = 0

    def is_repeat(self, author: Any, text: str, replace: bool) -> bool:
        so_far = self._text.get(author, "")
        if not text or not so_far or text != so_far:
            return False
        # Without a replace marker, only a repeat of 2+ deltas counts.
        return replace or self._deltas.get(author, 0) >= 2

    def accept(self, author: Any, text: str) -> None:
        if text:
            self._text[author] = self._text.get(author, "") + text
            self._deltas[author] = self._deltas.get(author, 0) + 1

    def filter_contents(self, author: Any, contents: list[Any]) -> list[Any]:
        """Return contents without the repeated full-text content."""
        kept: list[Any] = []
        for content in contents:
            text = getattr(content, "text", None) if getattr(content, "type", None) == "text" else None
            if not text:
                kept.append(content)
                continue
            replace = getattr(content, "merge_mode", None) == "replace"
            if self.is_repeat(author, text, replace):
                self.dropped += 1
                continue
            if replace:
                self.unmatched_replace += 1
            else:
                self.accept(author, text)
            kept.append(content)
        return kept


def dedupe_event(deduper: StreamDeduper, event: Any, update_type: type) -> bool:
    """Filter one workflow event in place. Return False to drop it."""
    if getattr(event, "type", None) not in STREAM_EVENT_TYPES:
        return True
    update = getattr(event, "data", None)
    if not isinstance(update, update_type):
        return True
    contents = list(getattr(update, "contents", None) or [])
    if not contents:
        return True
    author = getattr(update, "author_name", None) or getattr(event, "executor_id", None)
    kept = deduper.filter_contents(author, contents)
    if len(kept) == len(contents):
        return True
    if not kept:
        return False
    update.contents = kept
    return True


class DedupedStream:
    """Async-iterable proxy that filters events and forwards other attributes."""

    def __init__(self, inner: Any, deduper: StreamDeduper, update_type: type) -> None:
        self._inner = inner
        self._deduper = deduper
        self._update_type = update_type

    def __getattr__(self, name: str) -> Any:
        return getattr(self._inner, name)

    async def _iterate(self):  # type: ignore[no-untyped-def]
        async for event in self._inner:
            if dedupe_event(self._deduper, event, self._update_type):
                yield event
        print(
            f"stream_dedupe: dropped={self._deduper.dropped} "
            f"unmatched_replace={self._deduper.unmatched_replace}",
            file=sys.stderr,
        )

    def __aiter__(self):  # type: ignore[no-untyped-def]
        return self._iterate()


def install_patch() -> None:
    """Wrap ``Workflow.run(stream=True)`` results with ``DedupedStream``."""
    from agent_framework import AgentResponseUpdate
    from agent_framework._workflows._workflow import Workflow

    if getattr(Workflow.run, "_stream_dedupe", False):
        return
    original = Workflow.run

    def run(self, *args, **kwargs):  # type: ignore[no-untyped-def]
        result = original(self, *args, **kwargs)
        if kwargs.get("stream"):
            return DedupedStream(result, StreamDeduper(), AgentResponseUpdate)
        return result

    run._stream_dedupe = True  # type: ignore[attr-defined]
    Workflow.run = run  # type: ignore[method-assign]
