# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Replay Go-recorded FXiaoke CRM object metadata scenarios."""

import asyncio
import sys
from pathlib import Path

import dex_connectors.sdk as sdk
import httpx
import pytest

import dex_connectors.fxiaoke as fxiaoke

ROOT = Path(__file__).parents[4]
sys.path.insert(0, str(ROOT / "conformance/runners/python"))
import connector_scenarios as conformance  # noqa: E402

SCENARIOS = conformance.load_scenarios(ROOT / "conformance/connectors/fxiaoke/scenarios.json")
CONNECTION = sdk.ConnectionRef("fxiaoke", "fxiaoke")
ADAPTER = conformance.PythonOperationAdapter(
    "fxiaoke",
    CONNECTION,
    fxiaoke,
    lambda http_client, recorder: fxiaoke.Client(
        fxiaoke.Config(
            employee_id="employee-123",
            max_response_bytes=16 if recorder.scenario["name"].endswith("oversized") else 1048576,
        ),
        conformance.static_credentials(
            CONNECTION,
            fxiaoke.Credentials(
                "" if recorder.scenario["name"].endswith("defect") else "FSAID_123",
                sdk.SecretString("" if recorder.scenario["name"].endswith("defect") else "app-secret"),
                sdk.SecretString("" if recorder.scenario["name"].endswith("defect") else "permanent-code"),
            ),
        ),
        http_client,
        conformance.SyntheticRandomSource(
            recorder.scenario.get("randomSeed", "SYNTHETIC_CONFORMANCE_fxiaoke_defect")
        ).read,
    ),
)


@pytest.mark.parametrize("scenario", SCENARIOS, ids=lambda scenario: scenario["name"])
async def test_connector_conformance(scenario: dict[str, object]) -> None:
    """Compare requests, outputs, and decisions with the Go recordings."""
    await conformance.replay(scenario, ADAPTER.invoke)


@pytest.mark.asyncio
async def test_concurrent_queries_share_token_exchange() -> None:
    token_requested = asyncio.Event()
    release_token = asyncio.Event()
    authorizations: list[str] = []
    tokens = 0

    async def answer(request: httpx.Request) -> httpx.Response:
        nonlocal tokens
        if request.url.path == "/oauth2.0/token":
            tokens += 1
            token_requested.set()
            await release_token.wait()
            return httpx.Response(
                200,
                json={
                    "errorCode": 0,
                    "accessToken": f"token-{tokens}",
                    "ea": "enterprise",
                    "expiresIn": 7200,
                },
            )
        authorizations.append(request.headers["Authorization"])
        return httpx.Response(200, json={"data": {"objects": []}})

    credentials = fxiaoke.Credentials("app", sdk.SecretString("secret"), sdk.SecretString("code"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        client = fxiaoke.Client(
            fxiaoke.Config(employee_id="employee"),
            conformance.static_credentials(CONNECTION, credentials),
            http_client,
        )
        operation = client.list_object_metadata()

        async def read(identity: str) -> None:
            call = sdk.Call(
                sdk.CallID(identity),
                CONNECTION,
                sdk.OperationRef("fxiaoke", "listObjectMetadata"),
                sdk.IdempotencyKey(""),
            )
            result = await operation.invoke(call, fxiaoke.ListObjectMetadataInput())
            assert result.branch == "listed"

        first = asyncio.create_task(read("00000000-0000-4000-8000-000000000001"))
        await asyncio.wait_for(token_requested.wait(), 5)
        second = asyncio.create_task(read("00000000-0000-4000-8000-000000000002"))
        release_token.set()
        await asyncio.gather(first, second)
    assert tokens == 1
    assert authorizations == ["Bearer token-1", "Bearer token-1"]
