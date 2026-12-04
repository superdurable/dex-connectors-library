# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex Worker and Client verification for the Databricks Python Flow."""

import asyncio
import json
import os
from datetime import timedelta
from pathlib import Path
from typing import Any
from uuid import UUID, uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.databricks import (
    CancelJobRunInput,
    CancelledJobRun,
    Client,
    Config,
    CreateJobInput,
    Credentials,
    DeletedJob,
    DeleteJobInput,
    GetJobInput,
    GetJobRunInput,
    JobPage,
    JobRunPage,
    JobRunStatus,
    JobSummary,
    ListJobRunsInput,
    ListJobsInput,
    RunJobInput,
    StartedJobRun,
    UpdateJobNameInput,
    new_connection,
)

from .flow import CONNECTION_NAME, JobRunInspectionFlow
from .operations import (
    CancelJobRunFlow,
    CreateJobFlow,
    DeleteJobFlow,
    GetJobFlow,
    ListJobRunsFlow,
    ListJobsFlow,
    RunJobFlow,
    UpdateJobNameFlow,
)


@pytest.mark.asyncio
async def test_job_run_inspection_retries_503(tmp_path: Path) -> None:
    """Run the checked-in Flow across real Dex retry and persistence boundaries."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        assert request.url.path == "/api/2.2/jobs/runs/get"
        assert request.url.params.get("run_id") == "455644833"
        assert request.headers["Authorization"] == "Bearer sample-databricks-api-token"
        if len(requests) == 1:
            return httpx.Response(503)
        return httpx.Response(
            200,
            json={
                "run_id": 455644833,
                "status": {"state": "RUNNING"},
            },
        )

    reference = ConnectionRef("databricks", CONNECTION_NAME)
    credentials = Credentials(SecretString("sample-databricks-api-token"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flow = JobRunInspectionFlow(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"databricks-python-{uuid4().hex}"
                await client.start_flow(flow, flow_id, GetJobRunInput(run_id="455644833"))
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert result.single_output(JobRunStatus).id == "455644833"
                assert result.single_output(JobRunStatus).status == "RUNNING"
                assert len(requests) == 2
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()


async def test_databricks_record_flows(tmp_path: Path) -> None:
    """Run every operation Flow through Dex with its Go-recorded provider reply."""
    fixture = Path(__file__).parents[5] / "conformance/connectors/databricks/scenarios.json"
    sample_names = {
        "createJob": "createJob-success",
        "updateJobName": "updateJobName-success",
        "deleteJob": "deleteJob-success",
        "listJobs": "listJobs-listed",
        "getJob": "getJob-found",
        "listJobRuns": "listJobRuns-listed",
        "runJob": "runJob-started",
        "cancelJobRun": "cancelJobRun-cancelled",
    }
    cases = {
        "Databricks" + case["operation"][0].upper() + case["operation"][1:] + "Python": case
        for case in json.loads(fixture.read_text())["scenarios"]
        if case["name"] == sample_names.get(case["operation"])
    }
    replies = {}
    for case in cases.values():
        exchange = case["exchanges"][0]
        replies[(exchange["method"], exchange["path"])] = exchange
    received = []
    run_tokens = []
    retried_requests = [("POST", "/api/2.2/jobs/create"), ("POST", "/api/2.2/jobs/run-now")]

    def answer(request: httpx.Request) -> httpx.Response:
        target = (request.method, request.url.path)
        exchange = replies[target]
        for header, values in exchange["requestHeaders"].items():
            assert request.headers.get_list(header) == values
        assert sorted(request.url.params.multi_items()) == sorted(
            (name, value) for name, values in exchange.get("query", {}).items() for value in values
        )
        body = json.loads(request.content) if request.content else None
        if request.url.path.endswith("/run-now"):
            run_token = body["idempotency_token"]
            assert UUID(run_token)
            run_tokens.append(run_token)
            body["idempotency_token"] = exchange["requestBody"]["idempotency_token"]
        assert body == exchange.get("requestBody")
        received.append(target)
        if target in retried_requests and received.count(target) == 1:
            return httpx.Response(503)
        return httpx.Response(exchange["status"], content=exchange["body"])

    reference = ConnectionRef("databricks", CONNECTION_NAME)
    credentials = Credentials(SecretString("sample-databricks-api-token"))
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flows: list[tuple[dex.Flow[Any], type[object], type[object]]] = [
            (CreateJobFlow(connection), CreateJobInput, JobSummary),
            (UpdateJobNameFlow(connection), UpdateJobNameInput, JobSummary),
            (DeleteJobFlow(connection), DeleteJobInput, DeletedJob),
            (ListJobsFlow(connection), ListJobsInput, JobPage),
            (GetJobFlow(connection), GetJobInput, JobSummary),
            (ListJobRunsFlow(connection), ListJobRunsInput, JobRunPage),
            (RunJobFlow(connection), RunJobInput, StartedJobRun),
            (CancelJobRunFlow(connection), CancelJobRunInput, CancelledJobRun),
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
                    flow_id = f"databricks-python-{uuid4().hex}"
                    request = dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                    await client.start_flow(flow, flow_id, codecs.resolve(input_type).decode(request))
                    result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    encoded = codecs.resolve(output_type).encode(result.single_output(output_type))
                    assert isinstance(encoded.data, str)
                    assert json.loads(encoded.data) == case["expected"]["output"]
            assert sorted(received) == sorted([*replies, *retried_requests])
            assert len(run_tokens) == 2 and run_tokens[0] == run_tokens[1]
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
