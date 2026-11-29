# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Verify Harvest retries, send limits and persisted results through a Dex Worker."""

import asyncio
import json
import os
import re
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
from examples.account_creations.flow import AccountCreation, HarvestAccountCreationFlow
from examples.account_deletions.flow import AccountDeletion, HarvestAccountDeletionFlow
from examples.account_updates.flow import AccountUpdate, HarvestAccountUpdateFlow

from .flow import AccountRead, HarvestAccountReadFlow


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("method", "exhaust_send_budget"),
    [
        ("GET", False),
        ("DELETE", False),
        ("PATCH", False),
        ("POST", False),
        ("POST", True),
    ],
)
async def test_account_operations(tmp_path: Path, method: str, exhaust_send_budget: bool) -> None:
    fixture = Path(
        os.environ.get(
            "CONNECTOR_CONFORMANCE_FIXTURE",
            Path(__file__).resolve().parents[5] / "conformance/connectors/harvest/scenarios.json",
        )
    )
    cases = []
    for case in json.loads(fixture.read_bytes())["scenarios"]:
        if case["operation"] == "stopTimeEntry":
            matches = method == "PATCH" and case["name"] in (
                "stopTimeEntry-reconcile-after-unknown",
                "stopTimeEntry-readback-running",
            )
        else:
            use_wide_id = (
                method == "DELETE"
                or case["operation"] == "getClient"
                or (method == "PATCH" and "id" in case["input"])
            )
            matches = (
                case["name"] == case["operation"] + ("-wide-id" if use_wide_id else "-success")
                and case["exchanges"][0]["method"] == method
            )
        if matches:
            cases.append(case)
    assert len(cases) == {"GET": 20, "DELETE": 10, "PATCH": 12, "POST": 10}[method]
    scripts = {}
    routes = {}
    counts: Counter[str] = Counter()
    for case in cases:
        exchanges = case["exchanges"]
        if case["operation"] != "stopTimeEntry":
            reply = exchanges[0]
            if exhaust_send_budget:
                exchanges = [dict(reply, status=500)] * 3
            elif method == "DELETE":
                exchanges = [dict(reply, status=500), dict(reply, status=404, body='{"error":"absent"}')]
            else:
                exchanges = [dict(reply, status=500 if method == "POST" else 503), reply]
        scripts[case["name"]] = exchanges
        for exchange in exchanges:
            routes[
                (exchange["method"], exchange["path"], "started_time" in exchange.get("requestBody", {}))
            ] = case["name"]

    def answer(request: httpx.Request) -> httpx.Response:
        path = request.url.path.removeprefix("/v2")
        body = json.loads(request.content) if request.content else {}
        name = routes[(request.method, path, "started_time" in body)]
        exchange = scripts[name][counts[name]]
        assert (request.method, path) == (exchange["method"], exchange["path"])
        assert dict(request.url.params.multi_items()) == {
            key: values[0] for key, values in exchange.get("query", {}).items()
        }
        for key, values in exchange["requestHeaders"].items():
            assert request.headers[key] == values[0]
        if "requestBody" in exchange:
            assert json.loads(request.content) == exchange["requestBody"]
        else:
            assert not request.content
            assert "Content-Type" not in request.headers
        counts[name] += 1
        return httpx.Response(exchange["status"], text=exchange["body"])

    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    reference = ConnectionRef("harvest", "harvest")
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http:
        client = Client(
            Config(account_id="123"),
            StaticCredentialProvider({reference: Credentials(SecretString("test-secret-key"))}),
            http,
        )
        connection = new_connection(client, reference)
        flow = {
            "GET": HarvestAccountReadFlow,
            "POST": HarvestAccountCreationFlow,
            "PATCH": HarvestAccountUpdateFlow,
            "DELETE": HarvestAccountDeletionFlow,
        }[method](connection)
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
                    flow_id = f"harvest-{case['operation']}-{uuid4().hex}"
                    operation = case["operation"]

                    def field_name(key: str) -> str:
                        return re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "_", key).lower()

                    arguments = {field_name(key): value for key, value in case["input"].items()}
                    if method == "POST":
                        payload = {"operation": operation, **arguments}
                        if "line_items" in payload:
                            payload["line_items"] = [
                                {field_name(key): value for key, value in item.items()}
                                for item in payload["line_items"]
                            ]
                        start = (
                            dex.CodecRegistry()
                            .resolve(AccountCreation)
                            .decode(dex.Value(dex.WireKind.JSON, json.dumps(payload)))
                        )
                    elif method == "DELETE":
                        start = AccountDeletion(operation, arguments["id"])
                    elif method == "PATCH":
                        start = AccountUpdate(operation, **arguments)
                    else:
                        start = AccountRead(operation, **arguments)
                    await dex_client.start_flow(flow, flow_id, start)
                    result = await dex_client.wait_for_flow(flow_id, timedelta(seconds=60))
                    if exhaust_send_budget:
                        assert result.status == dex.FlowStatus.FAILED
                        assert "uncertain" in result.error_message.lower(), result.error_message
                    else:
                        assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                        assert result.single_output(dict[str, Any]) == case["expected"]["output"]

                await asyncio.gather(*(verify(case) for case in cases))
            assert counts == {name: len(exchanges) for name, exchanges in scripts.items()}
        finally:
            await worker.stop()
            await serving
            cache.close()
