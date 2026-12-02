# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex coverage for the OneSpan Sign package and role Flows."""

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

from dex_connectors.onespan_sign import (
    AddSignerInput,
    Client,
    Config,
    CreatedPackage,
    CreateDraftPackageInput,
    Credentials,
    DeletedPackage,
    DeletePackageInput,
    GetSignerRoleInput,
    ListPackagesInput,
    ListSignerRolesInput,
    PackagesPage,
    RemoveSignerInput,
    SendPackageInput,
    SentPackage,
    SignerRoleID,
    SignerRoleIDsPage,
    TrashedPackage,
    TrashPackageInput,
    UpdatedPackage,
    UpdatePackageNameInput,
    UpdateSignerInput,
    new_connection,
)

from .flow import CONNECTION_NAME
from .operations import (
    AddSignerFlow,
    CreateDraftPackageFlow,
    DeletePackageFlow,
    GetSignerRoleFlow,
    ListPackagesFlow,
    ListSignerRolesFlow,
    RemoveSignerFlow,
    SendPackageFlow,
    TrashPackageFlow,
    UpdatePackageNameFlow,
    UpdateSignerFlow,
)


@pytest.mark.asyncio
async def test_onespan_package_flows(tmp_path: Path) -> None:
    """Run the Flows through Dex, including retry and the send cap."""
    fixture_path = Path(__file__).parents[6] / "conformance/connectors/onespan/sign/scenarios.json"
    scenarios = json.loads(fixture_path.read_text())["scenarios"]
    sample_names = {
        "listPackages": "listPackages-exact-integers",
        "createDraftPackage": "createDraftPackage-success",
        "updatePackageName": "updatePackageName-success",
        "sendPackage": "sendPackage-retry-then-sent",
        "trashPackage": "trashPackage-success",
        "deletePackage": "deletePackage-success",
        "listSignerRoles": "listSignerRoles-success",
        "getSignerRole": "getSignerRole-success",
        "addSigner": "addSigner-success",
        "updateSigner": "updateSigner-success",
        "removeSigner": "removeSigner-success",
    }
    cases = {case["operation"]: case for case in scenarios if case["name"] in sample_names.values()}
    pending: deque[dict[str, Any]] = deque()

    def answer(request: httpx.Request) -> httpx.Response:
        exchange = pending.popleft()
        assert request.method == exchange["method"]
        assert request.url.path == "/api" + exchange["path"]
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
    reference = ConnectionRef("onespan-sign", CONNECTION_NAME)
    credentials = StaticCredentialProvider(
        {reference: Credentials(SecretString("sample-onespan-sign-api-key"))}
    )
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(Config(base_url="http://127.0.0.1:12345/api"), credentials, http_client)
        connection = new_connection(provider, reference)
        send_package = SendPackageFlow(connection)
        flows: list[tuple[dex.Flow[Any], type[object], type[object], str]] = [
            (ListPackagesFlow(connection), ListPackagesInput, PackagesPage, "listPackages"),
            (
                CreateDraftPackageFlow(connection),
                CreateDraftPackageInput,
                CreatedPackage,
                "createDraftPackage",
            ),
            (UpdatePackageNameFlow(connection), UpdatePackageNameInput, UpdatedPackage, "updatePackageName"),
            (send_package, SendPackageInput, SentPackage, "sendPackage"),
            (TrashPackageFlow(connection), TrashPackageInput, TrashedPackage, "trashPackage"),
            (DeletePackageFlow(connection), DeletePackageInput, DeletedPackage, "deletePackage"),
            (ListSignerRolesFlow(connection), ListSignerRolesInput, SignerRoleIDsPage, "listSignerRoles"),
            (GetSignerRoleFlow(connection), GetSignerRoleInput, SignerRoleID, "getSignerRole"),
            (AddSignerFlow(connection), AddSignerInput, SignerRoleID, "addSigner"),
            (UpdateSignerFlow(connection), UpdateSignerInput, SignerRoleID, "updateSigner"),
            (RemoveSignerFlow(connection), RemoveSignerInput, SignerRoleID, "removeSigner"),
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
                    flow_id = f"onespan-sign-python-{operation}-{uuid4().hex}"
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
                send_case = cases["sendPackage"]
                ambiguous = {**send_case["exchanges"][0], "status": 500}
                pending.extend([ambiguous] * 3)
                flow_id = f"onespan-sign-send-cap-{uuid4().hex}"
                await dex_client.start_flow(
                    send_package, flow_id, SendPackageInput(package_id=send_case["input"]["packageId"])
                )
                result = await asyncio.wait_for(dex_client.wait_for_flow(flow_id, timedelta(seconds=30)), 40)
                assert result.status == dex.FlowStatus.FAILED
                assert "uncertain" in (result.error_message or "")
                assert not pending
        finally:
            await worker.stop()
            await worker_task
            cache.close()
