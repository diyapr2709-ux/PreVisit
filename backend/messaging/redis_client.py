"""
In-memory pub/sub for demo. Swap for real Redis without changing the interface.
"""
from collections import defaultdict
from typing import Any, Callable, Awaitable

_queues: dict[str, list[dict]] = defaultdict(list)
_subscribers: dict[str, list[Callable]] = defaultdict(list)


async def publish(channel: str, message: dict) -> None:
    _queues[channel].append(message)
    for callback in _subscribers.get(channel, []):
        result = callback(message)
        if hasattr(result, "__await__"):
            await result


async def subscribe(channel: str, callback: Callable) -> None:
    _subscribers[channel].append(callback)


def get_latest(channel: str) -> dict | None:
    if _queues[channel]:
        return _queues[channel][-1]
    return None


def clear_channel(channel: str) -> None:
    _queues[channel].clear()
