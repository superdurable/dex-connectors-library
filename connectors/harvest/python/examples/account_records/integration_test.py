# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Exercise each account read and a provider retry through a Dex Worker."""

import asyncio
import json
import os
from collections import Counter
from datetime import timedelta
from pathlib import Path
from typing import Any
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.harvest import Client, Config, Credentials, new_connection
from examples.account_deletions.flow import AccountDeletion, HarvestAccountDeletionFlow

from .flow import AccountRead, HarvestAccountReadFlow


@pytest.mark.asyncio
@pytest.mark.parametrize("is_deletion", [False, True], ids=["reads", "deletions"])
async def test_account_operations(tmp_path: Path, is_deletion: bool) -> None:
    fixture = Path(
        os.environ.get(
            "CONNECTOR_CONFORMANCE_FIXTURE",
            Path(__file__).resolve().parents[5] / "conformance/connectors/harvest/scenarios.json",
        )
    )
    cases = [
        case
        for case in json.loads(fixture.read_bytes())["scenarios"]
        if (
            case["name"].endswith("-wide-id")
            if is_deletion or case["operation"] == "getClient"
            else case["name"].endswith("-success")
        )
        and case["exchanges"][0]["method"] == ("DELETE" if is_deletion else "GET")
    ]
    assert len({case["operation"] for case in cases}) == (10 if is_deletion else 20)
    exchanges = {case["exchanges"][0]["path"]: case["exchanges"][0] for case in cases}
    counts: Counter[str] = Counter()

    def answer(request: httpx.Request) -> httpx.Response:
        path = request.url.path.removeprefix("/v2")
        exchange = exchanges[path]
        assert request.method == exchange["method"]
        assert dict(request.url.params.multi_items()) == {
            name: values[0] for name, values in exchange.get("query", {}).items()
        }
        for name, values in exchange["requestHeaders"].items():
            assert request.headers[name] == values[0]
        counts[path] += 1
        if is_deletion:
            return httpx.Response(500 if counts[path] == 1 else 404, json={"error": "absent"})
        if counts[path] == 1:
            return httpx.Response(503)
        return httpx.Response(200, text=exchange["body"])

    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    reference = ConnectionRef("harvest", "harvest")
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http:
        client = Client(
            Config(account_id="123"),
            StaticCredentialProvider({reference: Credentials(SecretString("test-secret-key"))}),
            http,
        )
        connection = new_connection(client, reference)
        flow = HarvestAccountDeletionFlow(connection) if is_deletion else HarvestAccountReadFlow(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 26))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        serving = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=20)
            async with dex.AsyncClient(
                registry, cache, dex.ClientOptions(server_address=address)
            ) as dex_client:

                async def verify(case: dict[str, Any]) -> None:
                    arguments = dict(case["input"])
                    for wire, field in [
                        ("clientId", "client_id"),
                        ("projectId", "project_id"),
                        ("perPage", "per_page"),
                        ("isActive", "is_active"),
                    ]:
                        if wire in arguments:
                            arguments[field] = arguments.pop(wire)
                    flow_id = f"harvest-{case['operation']}-{uuid4().hex}"
                    start = (
                        AccountDeletion(case["operation"], arguments["id"])
                        if is_deletion
                        else AccountRead(case["operation"], **arguments)
                    )
                    await dex_client.start_flow(flow, flow_id, start)
                    result = await dex_client.wait_for_flow(flow_id, timedelta(seconds=60))
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    assert result.single_output(dict[str, Any]) == case["expected"]["output"]

                await asyncio.gather(*(verify(case) for case in cases))
            assert counts == {path: 2 for path in exchanges}
        finally:
            await worker.stop()
            await serving
            cache.close()
