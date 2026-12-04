# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Run the ElevenLabs operation Flows through a local Dex stack."""

import asyncio
import json
import os
from base64 import b64decode
from datetime import timedelta
from email import policy
from email.parser import BytesParser
from pathlib import Path
from typing import Any
from uuid import uuid4

import dex
import httpx
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.elevenlabs import (
    Client,
    Config,
    Credentials,
    DeletedHistoryItem,
    DeletedVoice,
    EditedVoiceMetadata,
    EditVoiceMetadataInput,
    GetVoiceInput,
    HistoryItemIdentityInput,
    HistoryItemMetadata,
    HistoryItemsPage,
    ListHistoryItemsInput,
    ListModelsInput,
    ModelsList,
    UpdatedVoiceSettings,
    UpdateVoiceSettingsInput,
    Voice,
    new_connection,
)

from .flow import CONNECTION_NAME
from .operations import (
    DeleteHistoryItemFlow,
    DeleteVoiceFlow,
    EditVoiceMetadataFlow,
    GetHistoryItemFlow,
    GetVoiceFlow,
    ListHistoryItemsFlow,
    ListModelsFlow,
    UpdateVoiceSettingsFlow,
)


async def test_elevenlabs_record_flows(tmp_path: Path) -> None:
    """Run every operation Flow through Dex with its Go-recorded provider reply."""
    fixture = Path(__file__).parents[5] / "conformance/connectors/elevenlabs/scenarios.json"
    sample_names = {
        "listModels": "listModels-listed",
        "listHistoryItems": "listHistoryItems-success",
        "getHistoryItem": "getHistoryItem-success",
        "deleteHistoryItem": "deleteHistoryItem-success",
        "getVoice": "getVoice-found",
        "editVoiceMetadata": "editVoiceMetadata-success",
        "deleteVoice": "deleteVoice-success",
        "updateVoiceSettings": "updateVoiceSettings-updated",
    }
    cases = {
        "ElevenLabs" + case["operation"][0].upper() + case["operation"][1:] + "Python": case
        for case in json.loads(fixture.read_text())["scenarios"]
        if case["name"] == sample_names.get(case["operation"])
    }
    replies = {}
    for case in cases.values():
        exchange = case["exchanges"][0]
        replies[(exchange["method"], exchange["path"])] = exchange
    received = []
    retry_target = ("POST", "/v1/voices/voice_meridian/settings/edit")

    def answer(request: httpx.Request) -> httpx.Response:
        target = (request.method, request.url.path)
        exchange = replies[target]
        content_type = request.headers.get("Content-Type", "")
        for header, values in exchange["requestHeaders"].items():
            if values == ["multipart/form-data"]:
                assert content_type.startswith("multipart/form-data; boundary=")
            else:
                assert request.headers.get_list(header) == values
        assert sorted(request.url.params.multi_items()) == sorted(
            (name, value) for name, values in exchange.get("query", {}).items() for value in values
        )
        expected = exchange.get("requestBody")
        if isinstance(expected, dict) and "$multipart" in expected:
            message = BytesParser(policy=policy.default).parsebytes(
                b"Content-Type: " + content_type.encode() + b"\r\n\r\n" + request.content
            )
            actual_parts = [
                (part["Content-Disposition"], part.get_payload(decode=True)) for part in message.iter_parts()
            ]
            assert actual_parts == [
                (part["headers"]["Content-Disposition"][0], b64decode(part["bodyBase64"]))
                for part in expected["$multipart"]
            ]
        else:
            body = json.loads(request.content) if request.content else None
            assert body == expected
        received.append(target)
        if target == retry_target and received.count(target) == 1:
            return httpx.Response(503)
        return httpx.Response(exchange["status"], content=exchange["body"])

    reference = ConnectionRef("elevenlabs", CONNECTION_NAME)
    credentials = Credentials(SecretString("test-key-123"))
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flows: list[tuple[dex.Flow[Any], type[object], type[object]]] = [
            (ListModelsFlow(connection), ListModelsInput, ModelsList),
            (ListHistoryItemsFlow(connection), ListHistoryItemsInput, HistoryItemsPage),
            (GetHistoryItemFlow(connection), HistoryItemIdentityInput, HistoryItemMetadata),
            (DeleteHistoryItemFlow(connection), HistoryItemIdentityInput, DeletedHistoryItem),
            (GetVoiceFlow(connection), GetVoiceInput, Voice),
            (EditVoiceMetadataFlow(connection), EditVoiceMetadataInput, EditedVoiceMetadata),
            (DeleteVoiceFlow(connection), GetVoiceInput, DeletedVoice),
            (UpdateVoiceSettingsFlow(connection), UpdateVoiceSettingsInput, UpdatedVoiceSettings),
        ]
        registry = dex.Registry([flow for flow, _, _ in flows], allow_async_handlers=True)
        codecs = dex.CodecRegistry()
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                for flow, input_type, output_type in flows:
                    case = cases[flow.get_flow_type()]
                    flow_id = f"elevenlabs-python-{uuid4().hex}"
                    request = dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                    await client.start_flow(flow, flow_id, codecs.resolve(input_type).decode(request))
                    result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    encoded = codecs.resolve(output_type).encode(result.single_output(output_type))
                    assert isinstance(encoded.data, str)
                    assert json.loads(encoded.data) == case["expected"]["output"]
            assert sorted(received) == sorted([*replies, retry_target])
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
