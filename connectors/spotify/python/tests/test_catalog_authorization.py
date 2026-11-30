# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Verify catalog authorization against the project connection's real credential store."""

import json
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from pathlib import Path
from uuid import uuid4

import httpx
import pytest
from dex_connectors.sdk import Call, CallID, ConnectionRef, OperationRef
from dex_connectors.sdk.projectconfig import (
    Configuration,
    ConfigurationStore,
    ConnectionConfiguration,
    ConnectionKey,
    ConnectionStore,
    CredentialMaterial,
    InMemoryObjectStore,
    LoadedProject,
    Scope,
    SnapshotRef,
)

from dex_connectors.spotify import GetArtistInput, new_project_connection

_ARTIST_ID = "0OdUWJ0sBjDrqHygGUXeCF"


class _SpotifyAuthorization:
    def __init__(
        self,
        store: ConnectionStore,
        key: ConnectionKey,
        expired: bool,
        reject_replacement: bool,
        oversized: bool,
    ) -> None:
        self.store = store
        self.key = key
        self.expired = expired
        self.reject_replacement = reject_replacement
        self.oversized = oversized
        self.events: list[str] = []

    async def answer(self, request: httpx.Request) -> httpx.Response:
        if request.url.host == "accounts.spotify.com":
            assert request.method == "POST" and request.url.path == "/api/token"
            self.events.append("renew")
            return httpx.Response(
                200,
                json={
                    "access_token": "replacement",
                    "refresh_token": "new-refresh",
                    "expires_in": 3600,
                    "token_type": "Bearer",
                    "scope": "playlist-read-private",
                },
            )
        assert request.url.path == f"/v1/artists/{_ARTIST_ID}"
        if request.headers["authorization"] == "Bearer previous":
            if self.expired:
                material, record = await self.store.read_credential_material(self.key)
                await self.store.replace_credential(
                    self.key,
                    record.revision,
                    replace(material, expires_at=datetime.now(UTC) - timedelta(seconds=1)),
                )
            self.events.append("reject")
            return httpx.Response(401, content=b"x" * (2048 if self.oversized else 1))
        assert request.headers["authorization"] == "Bearer replacement"
        self.events.append("read")
        return httpx.Response(
            401 if self.reject_replacement else 200, json={"id": _ARTIST_ID, "name": "Artist"}
        )


@pytest.mark.parametrize(
    ("expired", "reject_replacement", "oversized", "branch", "events"),
    [
        (True, False, False, "found", ["reject", "renew", "read"]),
        (True, True, False, "authorizationRevoked", ["reject", "renew", "read"]),
        (False, False, False, "authorizationRevoked", ["reject"]),
        (True, False, True, "invalidResponse", ["reject"]),
    ],
)
async def test_catalog_refreshes_rejected_project_credential_once(
    expired: bool, reject_replacement: bool, oversized: bool, branch: str, events: list[str]
) -> None:
    scope = Scope("local", "preview")
    objects = InMemoryObjectStore()
    store = ConnectionStore(objects, scope)
    key = ConnectionKey("spotify", "spotify-playlist-reader")
    credentials = json.loads(Path(__file__).with_name("refresh_agreement_cases.json").read_bytes())[0][
        "credentials"
    ]
    await store.replace_credential(
        key, 0, CredentialMaterial({**credentials, "access_token": "previous"}, None, "oauth2")
    )
    configuration = ConnectionConfiguration(
        "spotify", key.connection_name, "spotify", "spotify", {"maxResponseBytes": 1024}, "oauth2"
    )
    project = LoadedProject(
        Configuration(scope, 1, (configuration,)),
        SnapshotRef(f"{scope.prefix}/configuration/head", "version-1", "sha256:" + "0" * 64),
        store,
        ConfigurationStore(objects, scope),
    )
    exchange = _SpotifyAuthorization(store, key, expired, reject_replacement, oversized)
    transport = httpx.AsyncClient(transport=httpx.MockTransport(exchange.answer))
    connection = new_project_connection(project, key.connection_name, transport)
    try:
        call = Call(
            CallID(str(uuid4())),
            ConnectionRef("spotify", key.connection_name),
            OperationRef("spotify", "getArtist"),
        )
        attempt = await connection.get_artist().invoke(call, GetArtistInput(_ARTIST_ID))
        assert attempt.branch == branch
        assert exchange.events == events
        material, _ = await store.read_credential_material(key)
        assert material.credentials["access_token"] == ("replacement" if "renew" in events else "previous")
        if "renew" in events:
            assert material.credentials["refresh_token"] == "new-refresh"
    finally:
        await connection.aclose()
        await project.close()
