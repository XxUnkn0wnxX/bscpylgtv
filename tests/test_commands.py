import asyncio
import json
import sys
from unittest.mock import AsyncMock, call

import pytest

from bscpylgtv import WebOsClient, endpoints as ep, utils
from bscpylgtv.exceptions import PyLGTVCmdError


def run_cli(monkeypatch, *args):
    monkeypatch.setattr(sys, "argv", ["bscpylgtvcommand", *args])
    utils.bscpylgtvcommand()


def offline_client(monkeypatch):
    client = WebOsClient("tv", client_key="fixture", states=[])
    client.connect = AsyncMock()
    client.disconnect = AsyncMock()
    client.luna_request = AsyncMock(return_value={"returnValue": True})
    monkeypatch.setattr(WebOsClient, "create", AsyncMock(return_value=client))
    return client


def test_original_settings_commands_and_current_api(monkeypatch):
    client = offline_client(monkeypatch)
    run_cli(
        monkeypatch,
        "tv",
        "set_current_picture_settings",
        '{"peakBrightness": "high"}',
        ",",
        "set_current_picture_settings",
        '{"ai_Picture": "off"}',
        "aiPicture",
        "false",
        ",",
        "set_option_settings",
        '{"screenOff": "on"}',
        ",",
        "set_other_settings",
        '{"eotf": "hlg"}',
        ",",
        "set_current_picture_mode",
        "expert1",
        "aiPicture",
        ",",
        "set_settings",
        "picture",
        '{"peakBrightness": "high"}',
        ",",
        "set_current_picture_settings",
        '{"truMotionMode": "user"}',
        "picture",
        "true",
    )
    expected = [
        {"category": "picture", "settings": {"peakBrightness": "high"}},
        {
            "category": "aiPicture",
            "settings": {"ai_Picture": "off"},
            "current_app": False,
        },
        {"category": "option", "settings": {"screenOff": "on"}},
        {"category": "other", "settings": {"eotf": "hlg"}},
        {"category": "aiPicture", "settings": {"pictureMode": "expert1"}},
        {"category": "picture", "settings": {"peakBrightness": "high"}},
        {
            "category": "picture",
            "settings": {"truMotionMode": "user"},
            "current_app": True,
        },
    ]
    assert client.luna_request.await_args_list == [
        call(ep.LUNA_SET_SYSTEM_SETTINGS, payload) for payload in expected
    ]
    client.connect.assert_awaited_once()
    client.disconnect.assert_awaited_once()


def test_list_commands_offline(monkeypatch, capsys):
    create = AsyncMock()
    monkeypatch.setattr(WebOsClient, "create", create)
    run_cli(monkeypatch, "--list-commands")
    output = capsys.readouterr().out
    assert (
        "set_current_picture_settings(settings, category='picture', current_app=None)"
        in output
    )
    assert "set_settings(category, settings, current_app=None)" in output
    assert "get_power_state()" in output
    assert "set_power_state(" not in output
    assert "subscribe_volume(" not in output
    assert ("set_contrast(" in output) == hasattr(WebOsClient, "set_contrast")
    create.assert_not_awaited()


@pytest.mark.parametrize(
    "bad_command", [["missing_setter"], ["set_settings", "picture"], ["volume"], ["42"]]
)
def test_entire_batch_checked_before_connecting(monkeypatch, capsys, bad_command):
    create = AsyncMock()
    monkeypatch.setattr(WebOsClient, "create", create)
    with pytest.raises(SystemExit) as err:
        run_cli(monkeypatch, "tv", "power_off", ",", *bad_command)
    assert err.value.code == 2
    assert "--list-commands" in capsys.readouterr().err
    create.assert_not_awaited()


def test_command_error_stops_batch_and_disconnects(monkeypatch):
    client = offline_client(monkeypatch)
    client.luna_request.side_effect = PyLGTVCmdError(
        {"error": "401 insufficient permissions"}
    )
    client.request = AsyncMock()
    with pytest.raises(PyLGTVCmdError, match="401"):
        run_cli(
            monkeypatch, "tv", "set_other_settings", '{"eotf":"hlg"}', ",", "volume_up"
        )
    client.luna_request.assert_awaited_once()
    client.request.assert_not_awaited()
    client.disconnect.assert_awaited_once()


@pytest.mark.asyncio
async def test_remote_commands_build_expected_requests():
    client = WebOsClient("tv", client_key="fixture", states=[])
    client.request = AsyncMock(return_value={"returnValue": True})
    for command, args, endpoint, payload in [
        (
            "change_sound_output",
            ["external_arc"],
            ep.CHANGE_SOUND_OUTPUT,
            {"output": "external_arc"},
        ),
        ("channel_up", [], ep.TV_CHANNEL_UP, None),
        ("channel_down", [], ep.TV_CHANNEL_DOWN, None),
        ("close_app", ["app"], ep.LAUNCHER_CLOSE, {"id": "app"}),
        ("insert_text", ["hello"], ep.INSERT_TEXT, {"text": "hello", "replace": False}),
        ("launch_app", ["app"], ep.LAUNCH, {"id": "app"}),
        (
            "launch_app_with_content_id",
            ["app", "item"],
            ep.LAUNCH,
            {"id": "app", "contentId": "item"},
        ),
        (
            "launch_app_with_params",
            ["app", {"x": 1}],
            ep.LAUNCH,
            {"id": "app", "params": {"x": 1}},
        ),
        ("power_on", [], ep.POWER_ON, None),
        ("set_channel", ["ch1"], ep.SET_CHANNEL, {"channelId": "ch1"}),
        ("take_screenshot", [], ep.TAKE_SCREENSHOT, None),
        ("turn_screen_off", [], ep.TURN_OFF_SCREEN, {"standbyMode": "active"}),
        ("turn_screen_on", [], ep.TURN_ON_SCREEN, {"standbyMode": "active"}),
        ("turn_screen_off", [4], ep.TURN_OFF_SCREEN_WO4, {"standbyMode": "active"}),
        ("turn_screen_on", [4], ep.TURN_ON_SCREEN_WO4, {"standbyMode": "active"}),
        ("volume_down", [], ep.VOLUME_DOWN, None),
        ("volume_up", [], ep.VOLUME_UP, None),
    ]:
        client.request.reset_mock()
        assert await getattr(client, command)(*args) == {"returnValue": True}
        expected = (endpoint,) if payload is None else (endpoint, payload)
        client.request.assert_awaited_once_with(*expected)

    client.command = AsyncMock()
    client.request.side_effect = [{"state": "Suspend"}, {"state": "Active"}]
    await client.power_off()
    client.command.assert_not_awaited()
    await client.power_off()
    client.command.assert_awaited_once_with("request", ep.POWER_OFF)


@pytest.mark.asyncio
async def test_input_failure_reaches_caller():
    client = WebOsClient("tv", client_key="fixture", states=[])
    client.connect_result = asyncio.get_running_loop().create_future()
    client.connect_result.set_result(True)
    client.request = AsyncMock(
        side_effect=PyLGTVCmdError({"error": "401 insufficient permissions"})
    )
    with pytest.raises(PyLGTVCmdError, match="401"):
        await client.button("INFO")
    assert client.connect_result.result() is True


@pytest.mark.asyncio
async def test_timeout_and_send_failure_clear_pending_requests():
    client = WebOsClient("tv", client_key="fixture", states=[], timeout_request=0.01)
    client.command = AsyncMock()
    with pytest.raises(asyncio.TimeoutError, match="No reply"):
        await client.subscribe_volume(AsyncMock())
    client.command.assert_awaited_once()
    assert not client.futures and not client.callbacks
    client.command.side_effect = OSError("socket closed")
    with pytest.raises(OSError, match="socket closed"):
        await client.get_volume()
    assert not client.futures


@pytest.mark.asyncio
async def test_error_without_payload_is_reported_as_a_tv_error():
    client = WebOsClient("tv", client_key="fixture", states=[])

    async def respond(message):
        uid = json.loads(message)["id"]
        client.futures[uid].set_result(
            {"id": uid, "type": "error", "error": "401 insufficient permissions"}
        )

    client.connection = AsyncMock()
    client.connection.send.side_effect = respond
    with pytest.raises(PyLGTVCmdError, match="401"):
        await client.get_software_info()
    assert not client.futures


@pytest.mark.asyncio
async def test_power_callback_requests_teardown_without_waiting_for_it():
    client = WebOsClient("tv", states=[], client_key="fixture")
    finished = asyncio.Event()

    async def connection():
        try:
            await asyncio.Event().wait()
        except asyncio.CancelledError:
            await finished.wait()

    task = asyncio.create_task(connection())
    client.connect_task = task
    await asyncio.sleep(0)
    callback = asyncio.create_task(client.set_power_state({"state": "Suspend"}))
    try:
        await asyncio.sleep(0)
        assert callback.done()
        await callback
    finally:
        finished.set()
        await asyncio.wait_for(task, 1)
    assert not client.is_connected()


@pytest.mark.asyncio
async def test_channel_closed_drops_stale_state_and_resubscribes_once():
    client = WebOsClient("tv", states=[], client_key="fixture")
    error = {"returnValue": False, "errorText": "broadcast already closed"}
    client._current_channel = {"channelId": "old"}
    client._channel_info = {"title": "old"}
    client.subscribe_current_channel = AsyncMock()
    await client.set_current_channel_state(error)
    assert client.current_channel is None and client.channel_info is None
    client.subscribe_current_channel.assert_not_awaited()

    client._current_appId = "com.webos.app.livetv"

    async def rejected(callback):
        await callback(error)
        raise PyLGTVCmdError(error)

    client.subscribe_current_channel.side_effect = rejected
    await client.set_current_channel_state(error)
    client.subscribe_current_channel.assert_awaited_once()
    assert client.current_channel is None
    client.subscribe_channel_info = AsyncMock()

    async def accepted(callback):
        await callback({"channelId": "new"})

    client.subscribe_current_channel.side_effect = accepted
    await client.set_current_channel_state(error)
    assert client.current_channel == {"channelId": "new"}


@pytest.mark.asyncio
async def test_subscription_callback_failure_reaches_waiter():
    client = WebOsClient("tv", states=[], client_key="fixture")
    queue = asyncio.Queue()
    queue.put_nowait({"payload": {"returnValue": True}})
    future = asyncio.get_running_loop().create_future()
    callback = AsyncMock(side_effect=ValueError("callback failed"))
    await asyncio.wait_for(client.callback_handler(queue, callback, future), 1)
    with pytest.raises(ValueError, match="callback failed"):
        await future


def test_cli_requests_hello_when_needed(monkeypatch):
    client = offline_client(monkeypatch)
    client._hello_info = {"deviceType": "tv"}
    run_cli(monkeypatch, "tv", "get_hello_info")
    assert WebOsClient.create.await_args.kwargs["get_hello_info"] is True
    assert WebOsClient.create.await_args.kwargs["timeout_request"] == 30


@pytest.mark.parametrize("value", ["-1", "nan", "inf"])
def test_invalid_timeout_stops_before_connecting(monkeypatch, value):
    offline_client(monkeypatch)
    with pytest.raises(SystemExit) as err:
        run_cli(monkeypatch, "--timeout_request", value, "tv", "get_volume")
    assert err.value.code == 2
    WebOsClient.create.assert_not_awaited()


def test_bad_settings_json_cannot_partially_execute_a_batch(monkeypatch, capsys):
    offline_client(monkeypatch)
    with pytest.raises(SystemExit) as err:
        run_cli(
            monkeypatch,
            "tv",
            "volume_up",
            ",",
            "set_current_picture_settings",
            "{bad json}",
        )
    assert err.value.code == 2
    assert "JSON object" in capsys.readouterr().err
    WebOsClient.create.assert_not_awaited()


@pytest.mark.asyncio
async def test_rejected_subscription_does_not_call_state_handler():
    client = WebOsClient("tv", states=[], client_key="fixture")
    callback = AsyncMock()
    client.callbacks[4] = callback
    future = asyncio.get_running_loop().create_future()
    client.futures[4] = future

    async def messages():
        yield json.dumps(
            {"id": 4, "type": "error", "error": "401 insufficient permissions"}
        )

    await client.consumer_handler(messages())
    assert future.result()["type"] == "error"
    callback.assert_not_awaited()
