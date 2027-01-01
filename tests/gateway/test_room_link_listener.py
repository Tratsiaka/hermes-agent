"""gateway.room_link: a host that never joins cross-machine rooms skips the internal RoomLink listener.

``ensure_room_runtime`` still runs the hosted-service pass (readiness needs it); only the loopback
listener -- and the api_server imports it drags in -- is skipped.
"""
import asyncio
import types

from gateway import room_link_listener, session_hosted_service


def _runner(room_link=None, *, with_flag=True):
    config = types.SimpleNamespace(**({"room_link": room_link} if with_flag else {}))
    return types.SimpleNamespace(config=config, adapters={})


def _patched(monkeypatch):
    started, hosted = [], []

    async def fake_start(runner):
        started.append(runner)

    async def fake_hosted(runner):
        hosted.append(runner)
        return None

    monkeypatch.setattr(room_link_listener, "_start", fake_start)
    monkeypatch.setattr(session_hosted_service, "ensure_hosted_service", fake_hosted)
    return started, hosted


def test_room_link_false_skips_the_listener(monkeypatch):
    started, hosted = _patched(monkeypatch)
    runner = _runner(False)
    asyncio.run(room_link_listener.ensure_room_runtime(runner))
    assert started == []
    assert hosted == [runner]


def test_room_link_true_starts_the_listener(monkeypatch):
    started, hosted = _patched(monkeypatch)
    runner = _runner(True)
    asyncio.run(room_link_listener.ensure_room_runtime(runner))
    assert started == [runner]
    assert hosted == [runner]


def test_missing_flag_defaults_to_starting_the_listener(monkeypatch):
    started, _ = _patched(monkeypatch)
    runner = _runner(with_flag=False)
    asyncio.run(room_link_listener.ensure_room_runtime(runner))
    assert started == [runner]
