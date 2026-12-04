# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex Worker and Client verification for the Jotform Python Flow."""

import asyncio
import json
import os
from datetime import timedelta
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.jotform import (
    Client,
    Config,
    CreateFormInput,
    CreateSubmissionInput,
    Credentials,
    FormMetadata,
    FormsPage,
    GetFormInput,
    GetSubmissionInput,
    ListFormsInput,
    ListFormSubmissionsInput,
    SubmissionsPage,
    UpdateFormTitleInput,
    UpdateSubmissionInput,
    WriteResult,
    new_connection,
)

from .flow import CONNECTION_NAME, FormInspectionFlow
from .operations import (
    CreateFormFlow,
    CreateSubmissionFlow,
    DeleteFormFlow,
    DeleteSubmissionFlow,
    GetFormFlow,
    ListFormSubmissionsFlow,
    UpdateFormTitleFlow,
    UpdateSubmissionFlow,
)


@pytest.mark.asyncio
async def test_form_inspection_retries_503(tmp_path: Path) -> None:
    """Run the checked-in Flow across real Dex retry and persistence boundaries."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        assert request.headers["APIKEY"] == "synthetic-api-key"
        assert request.url.path == "/user/forms"
        assert request.url.params["offset"] == "1"
        assert request.url.params["limit"] == "2"
        requests.append(request)
        if len(requests) == 1:
            return httpx.Response(503)
        return httpx.Response(
            200,
            json={
                "responseCode": 200,
                "content": [{"id": "241234567890123", "title": "Contact request", "status": "ENABLED"}],
            },
        )

    reference = ConnectionRef("jotform", CONNECTION_NAME)
    credentials = Credentials(SecretString("synthetic-api-key"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flow = FormInspectionFlow(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"jotform-python-{uuid4().hex}"
                await client.start_flow(flow, flow_id, ListFormsInput(offset=1, limit=2))
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert result.single_output(FormsPage).forms[0].id == "241234567890123"
                assert len(requests) == 2
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()


async def test_jotform_record_flows(tmp_path: Path) -> None:
    """Run every operation Flow through Dex with its Go-recorded provider reply."""
    fixture = Path(__file__).parents[5] / "conformance/connectors/jotform/scenarios.json"
    samples = {
        "getForm": "getForm-found",
        "listFormSubmissions": "listFormSubmissions-listed",
        "createForm": "createForm-created",
        "updateFormTitle": "updateFormTitle-updated",
        "deleteForm": "deleteForm-deleted",
        "createSubmission": "createSubmission-created",
        "updateSubmission": "updateSubmission-updated",
        "deleteSubmission": "deleteSubmission-deleted",
    }
    cases = {
        "Jotform" + case["operation"][0].upper() + case["operation"][1:] + "Python": case
        for case in json.loads(fixture.read_text())["scenarios"]
        if case["name"] == samples.get(case["operation"])
    }
    replies = {}
    for case in cases.values():
        exchange = case["exchanges"][0]
        replies[(exchange["method"], exchange["path"])] = exchange
    received = []
    retry_target = ("POST", "/form/123/submissions")

    def answer(request: httpx.Request) -> httpx.Response:
        target = (request.method, request.url.path)
        exchange = replies[target]
        for header, values in exchange["requestHeaders"].items():
            assert request.headers.get_list(header) == values
        assert sorted(request.url.params.multi_items()) == sorted(
            (name, value) for name, values in exchange.get("query", {}).items() for value in values
        )
        if "form" in exchange:
            assert parse_qs(request.content.decode(), keep_blank_values=True) == exchange["form"]
        else:
            body = json.loads(request.content) if request.content else None
            assert body == exchange.get("requestBody")
        received.append(target)
        if target == retry_target and received.count(target) == 1:
            return httpx.Response(503)
        return httpx.Response(exchange["status"], content=exchange["body"])

    reference = ConnectionRef("jotform", CONNECTION_NAME)
    credentials = Credentials(SecretString("test-key"))
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flows: list[tuple[dex.Flow[Any], type[object], type[object]]] = [
            (GetFormFlow(connection), GetFormInput, FormMetadata),
            (ListFormSubmissionsFlow(connection), ListFormSubmissionsInput, SubmissionsPage),
            (CreateFormFlow(connection), CreateFormInput, WriteResult),
            (UpdateFormTitleFlow(connection), UpdateFormTitleInput, WriteResult),
            (DeleteFormFlow(connection), GetFormInput, WriteResult),
            (CreateSubmissionFlow(connection), CreateSubmissionInput, WriteResult),
            (UpdateSubmissionFlow(connection), UpdateSubmissionInput, WriteResult),
            (DeleteSubmissionFlow(connection), GetSubmissionInput, WriteResult),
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
                    flow_id = f"jotform-python-{uuid4().hex}"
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
