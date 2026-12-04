# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex Worker and Client verification for the Dropbox Sign Python Flow."""

import asyncio
import json
import os
from datetime import timedelta
from email import policy
from email.parser import BytesParser
from pathlib import Path
from typing import Any
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.dropbox_sign import (
    CancellationQueued,
    Client,
    Config,
    Credentials,
    DeletedTemplate,
    GetSignatureRequestInput,
    ListSignatureRequestsInput,
    ListTemplatesInput,
    RemindSignatureRequestInput,
    SendSignatureRequestInput,
    SendSignatureRequestWithTemplateInput,
    SignatureRequestPage,
    SignatureRequestStatus,
    TemplateIdentityInput,
    TemplateMetadata,
    TemplatesPage,
    UpdatedSignerName,
    UpdateSignerNameInput,
    new_connection,
)

from .flow import CONNECTION_NAME, SignatureRequestInspectionFlow


@pytest.mark.asyncio
async def test_signature_request_inspection_retries_503(tmp_path: Path) -> None:
    """Run the checked-in Flow across real Dex retry and persistence boundaries."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    request_id = "fa5c8a0b0f492d768749333ad6fcc214c111e967"
    requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        assert request.url.path == f"/v3/signature_request/{request_id}"
        assert request.headers["Authorization"].startswith("Basic ")
        if len(requests) == 1:
            return httpx.Response(503)
        return httpx.Response(
            200,
            json={
                "signature_request": {
                    "signature_request_id": request_id,
                    "title": "Example agreement",
                    "is_complete": True,
                    "is_declined": False,
                    "has_error": False,
                },
            },
        )

    reference = ConnectionRef("dropbox-sign", CONNECTION_NAME)
    credentials = Credentials(SecretString("sample-dropbox-sign-api-key"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345/v3"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flow = SignatureRequestInspectionFlow(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"dropbox_sign-python-{uuid4().hex}"
                await client.start_flow(
                    flow,
                    flow_id,
                    GetSignatureRequestInput(signature_request_id=request_id),
                )
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert result.single_output(SignatureRequestStatus).id == request_id
                assert result.single_output(SignatureRequestStatus).is_complete
                assert len(requests) == 2
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()


@pytest.mark.asyncio
async def test_dropbox_sign_resource_flows(tmp_path: Path) -> None:
    """Replay provider requests from a Dex Worker, including a send retry."""
    from .operations import (
        CancelIncompleteSignatureRequestFlow,
        DeleteTemplateFlow,
        GetTemplateFlow,
        ListSignatureRequestsFlow,
        ListTemplatesFlow,
        RemindSignatureRequestFlow,
        SendSignatureRequestFlow,
        SendSignatureRequestWithTemplateFlow,
        UpdateSignerNameFlow,
    )

    fixture_path = Path(__file__).parents[6] / "conformance/connectors/dropbox/sign/scenarios.json"
    scenarios = json.loads(fixture_path.read_text())["scenarios"]
    sample_names = {
        "listSignatureRequests": "listSignatureRequests-success",
        "sendSignatureRequest": "sendSignatureRequest-success",
        "sendSignatureRequestWithTemplate": "sendSignatureRequestWithTemplate-success",
        "cancelIncompleteSignatureRequest": "cancelIncompleteSignatureRequest-success",
        "remindSignatureRequest": "remindSignatureRequest-success",
        "updateSignerName": "updateSignerName-success",
        "listTemplates": "listTemplates-success",
        "getTemplate": "getTemplate-success",
        "deleteTemplate": "deleteTemplate-success",
    }
    cases = {case["operation"]: case for case in scenarios if case["name"] in sample_names.values()}
    replies = {}
    send_target = ("POST", "/signature_request/send")
    received: list[tuple[str, str]] = []
    for case in cases.values():
        exchange = case["exchanges"][0]
        replies[exchange["method"], exchange["path"]] = exchange

    def answer(request: httpx.Request) -> httpx.Response:
        target = (request.method, request.url.path.removeprefix("/v3"))
        exchange = replies[target]
        content_type = request.headers.get("content-type", "")
        for header, values in exchange["requestHeaders"].items():
            if values == ["multipart/form-data"]:
                assert content_type.startswith("multipart/form-data; boundary=")
            else:
                assert request.headers.get_list(header) == values
        assert sorted(request.url.params.multi_items()) == sorted(
            (name, value) for name, values in exchange.get("query", {}).items() for value in values
        )
        if content_type.startswith("multipart/form-data;"):
            mime = BytesParser(policy=policy.default).parsebytes(
                f"Content-Type: {content_type}\r\n\r\n".encode() + request.content,
            )
            fields = {
                part.get_param("name", header="content-disposition"): part.get_content()
                for part in mime.iter_parts()
            }
            update = cases["updateSignerName"]["input"]
            assert fields == {"signature_id": update["signatureId"], "name": update["name"]}
        else:
            payload = json.loads(request.content) if request.content else None
            assert payload == exchange.get("requestBody")
        received.append(target)
        if target == send_target and received.count(target) == 1:
            return httpx.Response(503)
        return httpx.Response(exchange["status"], headers=exchange["headers"], content=exchange["body"])

    server_address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    reference = ConnectionRef("dropbox-sign", CONNECTION_NAME)
    credentials = StaticCredentialProvider(
        {reference: Credentials(SecretString("sample-dropbox-sign-api-key"))}
    )
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(Config(base_url="http://127.0.0.1:12345/v3"), credentials, http_client)
        connection = new_connection(provider, reference)
        flows: list[tuple[dex.Flow[Any], type[object], type[object], str]] = [
            (
                ListSignatureRequestsFlow(connection),
                ListSignatureRequestsInput,
                SignatureRequestPage,
                "listSignatureRequests",
            ),
            (
                SendSignatureRequestFlow(connection),
                SendSignatureRequestInput,
                SignatureRequestStatus,
                "sendSignatureRequest",
            ),
            (
                SendSignatureRequestWithTemplateFlow(connection),
                SendSignatureRequestWithTemplateInput,
                SignatureRequestStatus,
                "sendSignatureRequestWithTemplate",
            ),
            (
                CancelIncompleteSignatureRequestFlow(connection),
                GetSignatureRequestInput,
                CancellationQueued,
                "cancelIncompleteSignatureRequest",
            ),
            (
                RemindSignatureRequestFlow(connection),
                RemindSignatureRequestInput,
                SignatureRequestStatus,
                "remindSignatureRequest",
            ),
            (UpdateSignerNameFlow(connection), UpdateSignerNameInput, UpdatedSignerName, "updateSignerName"),
            (ListTemplatesFlow(connection), ListTemplatesInput, TemplatesPage, "listTemplates"),
            (GetTemplateFlow(connection), TemplateIdentityInput, TemplateMetadata, "getTemplate"),
            (DeleteTemplateFlow(connection), TemplateIdentityInput, DeletedTemplate, "deleteTemplate"),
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
                    payload = dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                    flow_input = codecs.resolve(input_type).decode(payload)
                    flow_id = f"dropbox-sign-python-{operation}-{uuid4().hex}"
                    await dex_client.start_flow(flow, flow_id, flow_input)
                    result = await asyncio.wait_for(
                        dex_client.wait_for_flow(flow_id, timedelta(seconds=30)), 40
                    )
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    output = result.single_output(output_type)
                    encoded = codecs.resolve(output_type).encode(output)
                    assert json.loads(encoded.data) == case["expected"]["output"]
            assert sorted(received) == sorted([*replies, send_target])
        finally:
            await worker.stop()
            await worker_task
            cache.close()
