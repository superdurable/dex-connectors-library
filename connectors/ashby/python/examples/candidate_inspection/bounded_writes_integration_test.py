# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Run Ashby bounded writes through a real Dex Worker."""

import asyncio
import json
import os
import sys
from datetime import timedelta
from pathlib import Path
from typing import Any
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.ashby import (
    ApplicationSummary,
    CandidateNoteSummary,
    CandidateProfile,
    ChangeApplicationStageInput,
    Client,
    Config,
    CreateApplicationInput,
    CreateCandidateInput,
    CreateCandidateNoteInput,
    CreateInterviewScheduleInput,
    CreateJobInput,
    Credentials,
    FeedbackRequestReceipt,
    InterviewScheduleSummary,
    JobSummary,
    RequestApplicationFeedbackInput,
    new_connection,
)

from . import bounded_writes
from .flow import CONNECTION_NAME

ROOT = Path(__file__).parents[5]
sys.path.insert(0, str(ROOT / "conformance/runners/python"))
from connector_scenarios import ExchangeRecorder, load_scenarios  # type: ignore[import-not-found]  # noqa: E402


@pytest.mark.asyncio
async def test_ashby_bounded_write_flows(tmp_path: Path) -> None:
    """Verify every added bounded write through a real Dex Worker."""
    scenarios = {
        case["name"]: case for case in load_scenarios(ROOT / "conformance/connectors/ashby/scenarios.json")
    }
    recorder: Any = None

    async def answer(request: httpx.Request) -> httpx.Response:
        response: httpx.Response = await recorder.answer(request)
        return response

    server_address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    reference = ConnectionRef("ashby", CONNECTION_NAME)
    credentials = Credentials(SecretString("sample-ashby-api-key"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:8848/api"),
            StaticCredentialProvider({reference: credentials}),
            http_client=http_client,
        )
        connection = new_connection(provider, reference)
        create_candidate = bounded_writes.CreateCandidateFlow(connection)
        change_stage = bounded_writes.ChangeApplicationStageFlow(connection)
        flows: list[tuple[dex.Flow[Any], type[object], type[object], str]] = [
            (
                bounded_writes.RequestApplicationFeedbackFlow(connection),
                RequestApplicationFeedbackInput,
                FeedbackRequestReceipt,
                "requestApplicationFeedback-requested",
            ),
            (
                bounded_writes.CreateInterviewScheduleFlow(connection),
                CreateInterviewScheduleInput,
                InterviewScheduleSummary,
                "createInterviewSchedule-nanosecondInterval",
            ),
            (
                bounded_writes.CreateApplicationFlow(connection),
                CreateApplicationInput,
                ApplicationSummary,
                "createApplication-created",
            ),
            (change_stage, ChangeApplicationStageInput, ApplicationSummary, "changeApplicationStage-changed"),
            (bounded_writes.CreateJobFlow(connection), CreateJobInput, JobSummary, "createJob-created"),
            (
                bounded_writes.CreateCandidateNoteFlow(connection),
                CreateCandidateNoteInput,
                CandidateNoteSummary,
                "createCandidateNote-created",
            ),
            (create_candidate, CreateCandidateInput, CandidateProfile, "createCandidate-success"),
        ]
        registry = dex.Registry([flow for flow, _, _, _ in flows], allow_async_handlers=True)
        flows.extend(
            [
                (
                    change_stage,
                    ChangeApplicationStageInput,
                    ApplicationSummary,
                    "changeApplicationStage-readBackAfterFailure",
                ),
                (create_candidate, CreateCandidateInput, CandidateProfile, "createCandidate-reachesSendCap"),
            ]
        )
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
                    recorder = ExchangeRecorder(case, case["callId"], "/api")
                    payload = dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                    flow_input = codecs.resolve(input_type).decode(payload)
                    flow_id = f"ashby-python-{name}-{uuid4().hex}"
                    await client.start_flow(flow, flow_id, flow_input)
                    result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=30)), 40)
                    recorder.assert_complete()
                    if case["expected"]["uncertain"]:
                        assert result.status == dex.FlowStatus.FAILED
                        assert "uncertain" in (result.error_message or "")
                        continue
                    assert result.status == dex.FlowStatus.COMPLETED, f"{name}: {result.error_message}"
                    encoded = codecs.resolve(output_type).encode(result.single_output(output_type))
                    assert isinstance(encoded.data, (str, bytes))
                    assert json.loads(encoded.data) == case["expected"]["output"]
        finally:
            await worker.stop()
            await worker_task
            cache.close()
