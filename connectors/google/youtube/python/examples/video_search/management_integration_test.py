# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Run YouTube management operations through a real Dex Worker."""

import asyncio
import json
import os
import re
from collections import deque
from datetime import timedelta
from pathlib import Path
from typing import Any
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.google_youtube import (
    ChannelsPage,
    Client,
    Config,
    CreatePlaylistInput,
    Credentials,
    DeletedPlaylist,
    DeletedPlaylistItem,
    DeletedVideo,
    GetPlaylistInput,
    GetVideoInput,
    ListChannelsInput,
    ListPlaylistsInput,
    ListVideoCategoriesInput,
    ListVideosInput,
    Playlist,
    PlaylistItem,
    PlaylistItemIDInput,
    PlaylistsPage,
    RatedVideo,
    RateVideoInput,
    UpdateChannelInput,
    UpdatedChannelDescription,
    UpdatedVideo,
    UpdatePlaylistInput,
    UpdateVideoInput,
    VideoCategoriesPage,
    VideosPage,
    new_connection,
)

from .operations import (
    CONNECTION_NAME,
    CreatePlaylistFlow,
    DeletePlaylistFlow,
    DeletePlaylistItemFlow,
    DeleteVideoFlow,
    GetPlaylistFlow,
    GetPlaylistItemFlow,
    ListChannelsFlow,
    ListPlaylistsFlow,
    ListVideoCategoriesFlow,
    ListVideosFlow,
    RateVideoFlow,
    UpdateChannelFlow,
    UpdatePlaylistFlow,
    UpdateVideoFlow,
)


@pytest.mark.asyncio
async def test_youtube_management_flows(tmp_path: Path) -> None:
    """Verify all operation results and bounded playlist creation through Dex."""
    fixture_path = Path(__file__).parents[6] / "conformance/connectors/google/youtube/scenarios.json"
    scenarios = {case["name"]: case for case in json.loads(fixture_path.read_text())["scenarios"]}
    pending: deque[dict[str, Any]] = deque()

    marker = ""

    def answer(request: httpx.Request) -> httpx.Response:
        nonlocal marker
        exchange = pending.popleft()
        assert request.method == exchange["method"]
        assert request.url.path == exchange["path"]
        assert sorted(request.url.params.multi_items()) == sorted(
            (name, value) for name, values in exchange.get("query", {}).items() for value in values
        )
        actual = json.loads(request.content) if request.content else None
        expected = exchange.get("requestBody")
        if request.method == "POST" and request.url.path.endswith("/playlists"):
            assert isinstance(actual, dict)
            description = actual["snippet"]["description"]
            match = re.search(r"\[dex-request:[0-9a-f]{32}\]$", description)
            assert match
            marker = match[0]
            expected = json.loads(re.sub(r"\[dex-request:[0-9a-f]{32}\]", marker, json.dumps(expected)))
        assert actual == expected
        for name, values in exchange["requestHeaders"].items():
            assert request.headers.get_list(name) == values
        body = exchange["body"]
        if marker:
            body = re.sub(r"\[dex-request:[0-9a-f]{32}\]", marker, body)
        return httpx.Response(exchange["status"], headers=exchange["headers"], content=body.encode())

    server_address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    reference = ConnectionRef("google", CONNECTION_NAME)
    credentials = Credentials(
        "google-oauth-manage",
        "app-id",
        SecretString("app-secret"),
        SecretString("youtube-token"),
        SecretString("refresh-token"),
    )
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(endpoint="http://127.0.0.1:12345/youtube/v3"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        create = CreatePlaylistFlow(connection)
        flows: list[tuple[dex.Flow[Any], type[object], type[object], str]] = [
            (ListChannelsFlow(connection), ListChannelsInput, ChannelsPage, "listChannels-listed"),
            (
                UpdateChannelFlow(connection),
                UpdateChannelInput,
                UpdatedChannelDescription,
                "updateChannel-updated",
            ),
            (ListVideosFlow(connection), ListVideosInput, VideosPage, "listVideos-listed"),
            (
                ListVideoCategoriesFlow(connection),
                ListVideoCategoriesInput,
                VideoCategoriesPage,
                "listVideoCategories-listed",
            ),
            (RateVideoFlow(connection), RateVideoInput, RatedVideo, "rateVideo-rated"),
            (DeleteVideoFlow(connection), GetVideoInput, DeletedVideo, "deleteVideo-deleted"),
            (UpdateVideoFlow(connection), UpdateVideoInput, UpdatedVideo, "updateVideo-updated"),
            (create, CreatePlaylistInput, Playlist, "createPlaylist-created"),
            (GetPlaylistItemFlow(connection), PlaylistItemIDInput, PlaylistItem, "getPlaylistItem-found"),
            (
                DeletePlaylistItemFlow(connection),
                PlaylistItemIDInput,
                DeletedPlaylistItem,
                "deletePlaylistItem-deleted",
            ),
            (GetPlaylistFlow(connection), GetPlaylistInput, Playlist, "getPlaylist-found"),
            (ListPlaylistsFlow(connection), ListPlaylistsInput, PlaylistsPage, "listPlaylists-listed"),
            (UpdatePlaylistFlow(connection), UpdatePlaylistInput, Playlist, "updatePlaylist-updated"),
            (DeletePlaylistFlow(connection), GetPlaylistInput, DeletedPlaylist, "deletePlaylist-deleted"),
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
                for flow, input_type, output_type, name in flows:
                    case = scenarios[name]
                    pending.extend(case["exchanges"])
                    payload = dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                    flow_input = codecs.resolve(input_type).decode(payload)
                    flow_id = f"youtube-python-{name}-{uuid4().hex}"
                    await client.start_flow(flow, flow_id, flow_input)
                    result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=30)), 40)
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    encoded = codecs.resolve(output_type).encode(result.single_output(output_type))
                    assert isinstance(encoded.data, (str, bytes))
                    assert json.loads(encoded.data) == case["expected"]["output"]
                    assert not pending
                recovery = scenarios["createPlaylist-readbackConfirmed"]
                request = codecs.resolve(CreatePlaylistInput).decode(
                    dex.Value(dex.WireKind.JSON, json.dumps(recovery["input"]))
                )
                pending.extend(recovery["exchanges"])
                flow_id = f"youtube-create-readback-{uuid4().hex}"
                await client.start_flow(create, flow_id, request)
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=30)), 40)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert not pending

                pending.extend(scenarios["createPlaylist-uncertain"]["exchanges"])
                flow_id = f"youtube-create-send-cap-{uuid4().hex}"
                await client.start_flow(create, flow_id, request)
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=30)), 40)
                assert result.status == dex.FlowStatus.FAILED
                assert result.error_message and "uncertain" in result.error_message.lower()
                assert not pending
        finally:
            await worker.stop()
            await worker_task
            cache.close()
