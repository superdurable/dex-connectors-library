# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Run ZendeskSupport management operations through a real Dex Worker."""

import asyncio
import json
import os
import sys
from datetime import timedelta
from pathlib import Path
from typing import Any
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.telegram import (
    AnswerCallbackQueryInput,
    AnsweredQuery,
    AnswerInlineQueryInput,
    ChatActionResult,
    ChatAdministrators,
    ChatMemberSummary,
    Client,
    Config,
    Credentials,
    EditMessageTextInput,
    GetChatInput,
    GetChatMemberInput,
    GetFileInput,
    MessageActionResult,
    MessageReferenceInput,
    SendAnimationInput,
    SendAudioInput,
    SendChatActionInput,
    SendDocumentInput,
    SendLocationInput,
    SendMediaGroupInput,
    SendPhotoInput,
    SendStickerInput,
    SendVideoInput,
    SentMessage,
    SentMessages,
    SetChatDescriptionInput,
    SetChatTitleInput,
    TelegramFile,
    new_connection,
)

from . import operations
from .chat_lookup.flow import CONNECTION_NAME

ROOT = Path(__file__).parents[4]
sys.path.insert(0, str(ROOT / "conformance/runners/python"))
from connector_scenarios import ExchangeRecorder, load_scenarios  # type: ignore[import-not-found]  # noqa: E402


@pytest.mark.asyncio
async def test_telegram_management_flows(tmp_path: Path) -> None:
    """Verify all operation results and bounded Telegram media sends through Dex."""
    scenarios = {
        case["name"]: case for case in load_scenarios(ROOT / "conformance/connectors/telegram/scenarios.json")
    }
    recorder: Any = None

    async def answer(request: httpx.Request) -> httpx.Response:
        response: httpx.Response = await recorder.answer(request)
        return response

    server_address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    reference = ConnectionRef("telegram", CONNECTION_NAME)
    credentials = Credentials(SecretString("123456:fake_test_token"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:8848"),
            StaticCredentialProvider({reference: credentials}),
            http_client=http_client,
        )
        connection = new_connection(provider, reference)
        send_photo = operations.SendPhotoFlow(connection)
        get_chat_member = operations.GetChatMemberFlow(connection)
        edit_message_text = operations.EditMessageTextFlow(connection)
        send_media_group = operations.SendMediaGroupFlow(connection)
        send_location = operations.SendLocationFlow(connection)
        flows: list[tuple[dex.Flow[Any], type[object], type[object], str]] = [
            (edit_message_text, EditMessageTextInput, MessageActionResult, "editMessageText-success"),
            (
                operations.DeleteMessageFlow(connection),
                MessageReferenceInput,
                MessageActionResult,
                "deleteMessage-success",
            ),
            (
                operations.PinChatMessageFlow(connection),
                MessageReferenceInput,
                MessageActionResult,
                "pinChatMessage-success",
            ),
            (
                operations.UnpinChatMessageFlow(connection),
                MessageReferenceInput,
                MessageActionResult,
                "unpinChatMessage-success",
            ),
            (
                operations.SendChatActionFlow(connection),
                SendChatActionInput,
                ChatActionResult,
                "sendChatAction-success",
            ),
            (
                operations.AnswerCallbackQueryFlow(connection),
                AnswerCallbackQueryInput,
                AnsweredQuery,
                "answerCallbackQuery-success",
            ),
            (
                operations.AnswerInlineQueryFlow(connection),
                AnswerInlineQueryInput,
                AnsweredQuery,
                "answerInlineQuery-success",
            ),
            (operations.GetFileFlow(connection), GetFileInput, TelegramFile, "getFile-success"),
            (
                operations.GetChatAdministratorsFlow(connection),
                GetChatInput,
                ChatAdministrators,
                "getChatAdministrators-success",
            ),
            (get_chat_member, GetChatMemberInput, ChatMemberSummary, "getChatMember-success"),
            (operations.LeaveChatFlow(connection), GetChatInput, ChatActionResult, "leaveChat-success"),
            (
                operations.SetChatDescriptionFlow(connection),
                SetChatDescriptionInput,
                ChatActionResult,
                "setChatDescription-success",
            ),
            (
                operations.SetChatTitleFlow(connection),
                SetChatTitleInput,
                ChatActionResult,
                "setChatTitle-success",
            ),
            (operations.SendAnimationFlow(connection), SendAnimationInput, SentMessage, "sendAnimation-sent"),
            (operations.SendAudioFlow(connection), SendAudioInput, SentMessage, "sendAudio-sent"),
            (operations.SendDocumentFlow(connection), SendDocumentInput, SentMessage, "sendDocument-sent"),
            (send_photo, SendPhotoInput, SentMessage, "sendPhoto-sent"),
            (operations.SendStickerFlow(connection), SendStickerInput, SentMessage, "sendSticker-sent"),
            (operations.SendVideoFlow(connection), SendVideoInput, SentMessage, "sendVideo-sent"),
            (send_location, SendLocationInput, SentMessage, "sendLocation-sent"),
            (send_media_group, SendMediaGroupInput, SentMessages, "sendMediaGroup-sent"),
        ]
        registry = dex.Registry([flow for flow, _, _, _ in flows], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=server_address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=30)
            async with dex.AsyncClient(
                registry, cache, dex.ClientOptions(server_address=server_address)
            ) as client:
                codecs = dex.CodecRegistry()
                additional: list[tuple[dex.Flow[Any], type[object], type[object], str]] = [
                    (get_chat_member, GetChatMemberInput, ChatMemberSummary, "getChatMember-exact-int64"),
                    (
                        edit_message_text,
                        EditMessageTextInput,
                        MessageActionResult,
                        "editMessageText-exact-int64",
                    ),
                    (
                        send_media_group,
                        SendMediaGroupInput,
                        SentMessages,
                        "sendMediaGroup-exact-int64-and-caption",
                    ),
                    (send_location, SendLocationInput, SentMessage, "sendLocation-small-coordinates"),
                ]
                for flow, input_type, output_type, name in [*flows, *additional]:
                    case = scenarios[name]
                    recorder = ExchangeRecorder(case, case["callId"], "")
                    payload = dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                    flow_input = codecs.resolve(input_type).decode(payload)
                    flow_id = f"telegram-python-{name}-{uuid4().hex}"
                    await client.start_flow(flow, flow_id, flow_input)
                    result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=30)), 40)
                    recorder.assert_complete()
                    assert result.status == dex.FlowStatus.COMPLETED, f"{name}: {result.error_message}"
                    encoded = codecs.resolve(output_type).encode(result.single_output(output_type))
                    assert isinstance(encoded.data, (str, bytes))
                    assert json.loads(encoded.data) == case["expected"]["output"]
                sent = scenarios["sendPhoto-sent"]
                unavailable = {**scenarios["sendPhoto-serverError"]["exchanges"][0], "status": 503}
                case = {
                    **sent,
                    "exchanges": [unavailable, *sent["exchanges"]],
                    "expected": {**sent["expected"], "requestCount": 2},
                }
                recorder = ExchangeRecorder(case, case["callId"], "")
                request = codecs.resolve(SendPhotoInput).decode(
                    dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                )
                flow_id = f"telegram-photo-retry-{uuid4().hex}"
                await client.start_flow(send_photo, flow_id, request)
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=30)), 40)
                recorder.assert_complete()
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message

                case = scenarios["sendPhoto-uncertain"]
                recorder = ExchangeRecorder(case, case["callId"], "")
                flow_id = f"telegram-photo-uncertain-{uuid4().hex}"
                await client.start_flow(send_photo, flow_id, request)
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=30)), 40)
                recorder.assert_complete()
                assert result.status == dex.FlowStatus.FAILED
                assert result.error_message and "uncertain" in result.error_message.lower()
        finally:
            await worker.stop()
            await worker_task
            cache.close()
