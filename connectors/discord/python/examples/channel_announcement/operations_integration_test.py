# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex coverage for the Discord channel, member, and message Flows."""

import asyncio
import json
import os
from collections import deque
from datetime import timedelta
from pathlib import Path
from typing import Any
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.discord import (
    BanGuildMemberInput,
    Channel,
    Client,
    Config,
    CreateGuildChannelInput,
    Credentials,
    DeleteChannelInput,
    DeletedMessage,
    DeleteMessageInput,
    GetMessageInput,
    GuildChannels,
    GuildMemberChange,
    GuildMemberPage,
    GuildMemberRoleInput,
    KickGuildMemberInput,
    ListGuildChannelsInput,
    ListGuildMembersInput,
    Message,
    TimeoutGuildMemberInput,
    UnbanGuildMemberInput,
    UpdateChannelInput,
    new_connection,
)

from .flow import CONNECTION_NAME
from .operations import (
    AddGuildMemberRoleFlow,
    BanGuildMemberFlow,
    CreateGuildChannelFlow,
    DeleteChannelFlow,
    DeleteMessageFlow,
    GetMessageFlow,
    KickGuildMemberFlow,
    ListGuildChannelsFlow,
    ListGuildMembersFlow,
    RemoveGuildMemberRoleFlow,
    TimeoutGuildMemberFlow,
    UnbanGuildMemberFlow,
    UpdateChannelFlow,
)


@pytest.mark.asyncio
async def test_discord_operation_flows(tmp_path: Path) -> None:
    """Run the Flows through Dex, including channel creation read-back."""
    fixture_path = Path(__file__).parents[5] / "conformance/connectors/discord/scenarios.json"
    scenarios = json.loads(fixture_path.read_text())["scenarios"]
    sample_names = {
        "listGuildMembers": "listGuildMembers-success",
        "banGuildMember": "banGuildMember-success",
        "kickGuildMember": "kickGuildMember-success",
        "addGuildMemberRole": "addGuildMemberRole-success",
        "removeGuildMemberRole": "removeGuildMemberRole-success",
        "timeoutGuildMember": "timeoutGuildMember-equivalent-instant",
        "unbanGuildMember": "unbanGuildMember-success",
        "listGuildChannels": "listGuildChannels-success",
        "createGuildChannel": "createGuildChannel-recover-by-id",
        "updateChannel": "updateChannel-clear-topic",
        "deleteChannel": "deleteChannel-success",
        "getMessage": "getMessage-success",
        "deleteMessage": "deleteMessage-success",
    }
    cases = {case["operation"]: case for case in scenarios if case["name"] in sample_names.values()}
    pending: deque[dict[str, Any]] = deque()

    def answer(request: httpx.Request) -> httpx.Response:
        exchange = pending.popleft()
        assert request.method == exchange["method"]
        assert request.url.path == "/api/v10" + exchange["path"]
        assert sorted(request.url.params.multi_items()) == sorted(
            (name, value) for name, values in exchange.get("query", {}).items() for value in values
        )
        payload = json.loads(request.content) if request.content else None
        assert payload == exchange.get("requestBody")
        for header, values in exchange["requestHeaders"].items():
            assert request.headers.get_list(header) == values
        assert "Idempotency-Key" not in request.headers
        return httpx.Response(exchange["status"], headers=exchange["headers"], content=exchange["body"])

    server_address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    reference = ConnectionRef("discord", CONNECTION_NAME)
    credentials = StaticCredentialProvider(
        {reference: Credentials(SecretString("MTAxTESTbot.token-part.0123456789abcdef"))}
    )
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(Config(endpoint="http://127.0.0.1:12345/api/v10"), credentials, http_client)
        connection = new_connection(provider, reference)
        flows: list[tuple[dex.Flow[Any], type[object], type[object], str]] = [
            (ListGuildMembersFlow(connection), ListGuildMembersInput, GuildMemberPage, "listGuildMembers"),
            (BanGuildMemberFlow(connection), BanGuildMemberInput, GuildMemberChange, "banGuildMember"),
            (KickGuildMemberFlow(connection), KickGuildMemberInput, GuildMemberChange, "kickGuildMember"),
            (
                AddGuildMemberRoleFlow(connection),
                GuildMemberRoleInput,
                GuildMemberChange,
                "addGuildMemberRole",
            ),
            (
                RemoveGuildMemberRoleFlow(connection),
                GuildMemberRoleInput,
                GuildMemberChange,
                "removeGuildMemberRole",
            ),
            (
                TimeoutGuildMemberFlow(connection),
                TimeoutGuildMemberInput,
                GuildMemberChange,
                "timeoutGuildMember",
            ),
            (UnbanGuildMemberFlow(connection), UnbanGuildMemberInput, GuildMemberChange, "unbanGuildMember"),
            (ListGuildChannelsFlow(connection), ListGuildChannelsInput, GuildChannels, "listGuildChannels"),
            (CreateGuildChannelFlow(connection), CreateGuildChannelInput, Channel, "createGuildChannel"),
            (UpdateChannelFlow(connection), UpdateChannelInput, Channel, "updateChannel"),
            (DeleteChannelFlow(connection), DeleteChannelInput, Channel, "deleteChannel"),
            (GetMessageFlow(connection), GetMessageInput, Message, "getMessage"),
            (DeleteMessageFlow(connection), DeleteMessageInput, DeletedMessage, "deleteMessage"),
        ]
        registry = dex.Registry([flow for flow, _, _, _ in flows], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=server_address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=30)
            async with dex.AsyncClient(
                registry, cache, dex.ClientOptions(server_address=server_address)
            ) as dex_client:
                codecs = dex.CodecRegistry()
                for flow, input_type, output_type, operation in flows:
                    case = cases[operation]
                    pending.extend(case["exchanges"])
                    payload = dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                    flow_input = codecs.resolve(input_type).decode(payload)
                    flow_id = f"discord-python-{operation}-{uuid4().hex}"
                    await dex_client.start_flow(flow, flow_id, flow_input)
                    result = await asyncio.wait_for(
                        dex_client.wait_for_flow(flow_id, timedelta(seconds=30)), 40
                    )
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    output = result.single_output(output_type)
                    encoded = codecs.resolve(output_type).encode(output)
                    assert isinstance(encoded.data, (str, bytes))
                    assert json.loads(encoded.data) == case["expected"]["output"]
                    assert not pending
        finally:
            await worker.stop()
            await worker_task
            cache.close()
