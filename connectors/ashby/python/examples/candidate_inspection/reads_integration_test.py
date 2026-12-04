# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Run Ashby reads through a real Dex Worker."""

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
    ApplicationFeedbackPage,
    ApplicationPage,
    ApplicationSummary,
    CandidateNotePage,
    CandidatePage,
    CandidateProjectPage,
    CandidateSearchResults,
    Client,
    Config,
    Credentials,
    GetApplicationInput,
    GetInterviewInput,
    GetInterviewScheduleInput,
    GetJobInput,
    InterviewPage,
    InterviewSchedulePage,
    InterviewScheduleSummary,
    InterviewSummary,
    JobPage,
    JobSearchResults,
    JobSummary,
    ListApplicationFeedbackInput,
    ListApplicationsInput,
    ListCandidateNotesInput,
    ListCandidateProjectsInput,
    ListCandidatesInput,
    ListInterviewSchedulesInput,
    ListInterviewsInput,
    ListJobsInput,
    SearchCandidatesInput,
    SearchJobsInput,
    new_connection,
)

from . import reads
from .flow import CONNECTION_NAME

ROOT = Path(__file__).parents[5]
sys.path.insert(0, str(ROOT / "conformance/runners/python"))
from connector_scenarios import ExchangeRecorder, load_scenarios  # type: ignore[import-not-found]  # noqa: E402


@pytest.mark.asyncio
async def test_ashby_query_flows(tmp_path: Path) -> None:
    """Verify every added read through a real Dex Worker."""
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
        list_jobs = reads.ListJobsFlow(connection)
        flows: list[tuple[dex.Flow[Any], type[object], type[object], str]] = [
            (
                reads.ListApplicationFeedbackFlow(connection),
                ListApplicationFeedbackInput,
                ApplicationFeedbackPage,
                "listApplicationFeedback-listed",
            ),
            (
                reads.ListInterviewsFlow(connection),
                ListInterviewsInput,
                InterviewPage,
                "listInterviews-listed",
            ),
            (reads.GetInterviewFlow(connection), GetInterviewInput, InterviewSummary, "getInterview-found"),
            (
                reads.ListInterviewSchedulesFlow(connection),
                ListInterviewSchedulesInput,
                InterviewSchedulePage,
                "listInterviewSchedules-listed",
            ),
            (
                reads.GetInterviewScheduleFlow(connection),
                GetInterviewScheduleInput,
                InterviewScheduleSummary,
                "getInterviewSchedule-found",
            ),
            (
                reads.ListApplicationsFlow(connection),
                ListApplicationsInput,
                ApplicationPage,
                "listApplications-listed",
            ),
            (
                reads.GetApplicationFlow(connection),
                GetApplicationInput,
                ApplicationSummary,
                "getApplication-found",
            ),
            (list_jobs, ListJobsInput, JobPage, "listJobs-listed"),
            (reads.GetJobFlow(connection), GetJobInput, JobSummary, "getJob-found"),
            (reads.SearchJobsFlow(connection), SearchJobsInput, JobSearchResults, "searchJobs-found"),
            (
                reads.ListCandidateNotesFlow(connection),
                ListCandidateNotesInput,
                CandidateNotePage,
                "listCandidateNotes-listed",
            ),
            (
                reads.ListCandidateProjectsFlow(connection),
                ListCandidateProjectsInput,
                CandidateProjectPage,
                "listCandidateProjects-listed",
            ),
            (
                reads.SearchCandidatesFlow(connection),
                SearchCandidatesInput,
                CandidateSearchResults,
                "searchCandidates-found",
            ),
            (
                reads.ListCandidatesFlow(connection),
                ListCandidatesInput,
                CandidatePage,
                "listCandidates-listed",
            ),
        ]
        registry = dex.Registry([flow for flow, _, _, _ in flows], allow_async_handlers=True)
        flows.append((list_jobs, ListJobsInput, JobPage, "listJobs-unavailableThenListed"))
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
                    assert result.status == dex.FlowStatus.COMPLETED, f"{name}: {result.error_message}"
                    encoded = codecs.resolve(output_type).encode(result.single_output(output_type))
                    assert isinstance(encoded.data, (str, bytes))
                    assert json.loads(encoded.data) == case["expected"]["output"]
        finally:
            await worker.stop()
            await worker_task
            cache.close()
