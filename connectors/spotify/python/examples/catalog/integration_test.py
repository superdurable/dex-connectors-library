# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Exercise the catalog Step factories against a real Dex Worker and Client."""

import asyncio
import json
import os
from collections import Counter
from datetime import timedelta
from pathlib import Path
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

import dex_connectors.spotify as spotify

from .flow import CONNECTION_NAME, CatalogRequest, SpotifyCatalogFlow

_FIXTURES = Path(__file__).parents[5] / "conformance/connectors/spotify/scenarios.json"


_RESULT_TYPES = {
    "getTrack": spotify.TrackSummary,
    "getArtist": spotify.ArtistSummary,
    "getAlbum": spotify.AlbumSummary,
    "getPlaylist": spotify.PlaylistSummary,
    "searchTracks": spotify.TrackSummaryPage,
    "searchArtists": spotify.ArtistSummaryPage,
    "searchAlbums": spotify.AlbumSummaryPage,
    "searchPlaylists": spotify.PlaylistSummaryPage,
    "listArtistAlbums": spotify.AlbumSummaryPage,
    "listAlbumTracks": spotify.AlbumTrackPage,
    "listUserPlaylists": spotify.PlaylistSummaryPage,
}


class _CatalogResponses:
    def __init__(self, scenarios: list[dict]) -> None:
        self.exchanges = {}
        self.counts: Counter[str] = Counter()
        for scenario in scenarios:
            exchange = scenario["exchanges"][0]
            key = (exchange["path"], exchange.get("query", {}).get("type", [""])[0])
            self.exchanges[key] = (scenario["operation"], exchange)

    def answer(self, request: httpx.Request) -> httpx.Response:
        operation, exchange = self.exchanges[(request.url.path, request.url.params.get("type", ""))]
        assert dict(request.url.params) == {k: v[0] for k, v in exchange.get("query", {}).items()}
        assert request.headers["Authorization"] == "Bearer one-use-token"
        self.counts[operation] += 1
        if operation == "searchTracks" and self.counts[operation] == 1:
            return httpx.Response(503)
        return httpx.Response(200, content=exchange["body"])


@pytest.mark.asyncio
async def test_catalog_queries_from_dex(tmp_path: Path) -> None:
    """Compare every Flow result to Go and verify Dex retries the interrupted search."""
    fixtures = json.loads(Path(os.environ.get("CONNECTOR_CONFORMANCE_FIXTURE", _FIXTURES)).read_text())
    scenarios = list(
        {
            row["operation"]: row
            for row in reversed(fixtures["scenarios"])
            if row["expected"]["branch"] in ("found", "listed") and row["operation"] != "listPlaylistTracks"
        }.values()
    )
    assert {row["operation"] for row in scenarios} == set(_RESULT_TYPES)
    provider = _CatalogResponses(scenarios)
    reference = ConnectionRef("spotify", CONNECTION_NAME)
    credentials = spotify.Credentials("", SecretString(""), SecretString("one-use-token"), SecretString(""))
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    async with httpx.AsyncClient(transport=httpx.MockTransport(provider.answer)) as transport:
        client = spotify.Client(
            spotify.Config(), StaticCredentialProvider({reference: credentials}), transport
        )
        flow = SpotifyCatalogFlow(spotify.new_connection(client, reference))
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        try:
            async with dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address)) as worker:
                task = asyncio.create_task(worker.start())
                try:
                    await worker.wait_pull_registered(timeout=20)
                    async with dex.AsyncClient(
                        registry, cache, dex.ClientOptions(server_address=address)
                    ) as runner:
                        for row in scenarios:
                            fields = row["input"]
                            request = CatalogRequest(
                                operation=row["operation"],
                                resource_id=next(
                                    (
                                        fields[k]
                                        for k in ("trackId", "albumId", "artistId", "playlistId")
                                        if k in fields
                                    ),
                                    "",
                                ),
                                query=fields.get("query", ""),
                                market=fields.get("market", ""),
                                limit=fields.get("limit", 0),
                                offset=fields.get("offset", 0),
                                include_groups=tuple(fields.get("includeGroups", [])),
                            )
                            flow_id = "spotify-catalog-" + uuid4().hex
                            await runner.start_flow(flow, flow_id, request)
                            result = await runner.wait_for_flow(flow_id, timedelta(seconds=45))
                            assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                            result_type = _RESULT_TYPES[row["operation"]]
                            output = result.single_output(result_type)
                            encoded = dex.CodecRegistry().resolve(result_type).encode(output)
                            assert json.loads(encoded.data) == row["expected"]["output"]
                            assert provider.counts[row["operation"]] == (
                                2 if row["operation"] == "searchTracks" else 1
                            )
                finally:
                    await worker.stop()
                    await task
        finally:
            cache.close()
