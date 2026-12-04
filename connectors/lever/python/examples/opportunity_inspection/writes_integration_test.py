# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Run Lever writes through a real Dex Worker."""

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

from dex_connectors.lever import (
    Client,
    Config,
    CreatedOpportunity,
    CreateInterviewInput,
    CreateNoteInput,
    CreateOpportunityInput,
    CreatePostingInput,
    CreateUserInput,
    Credentials,
    DeleteInterviewInput,
    DeleteNoteInput,
    InterviewIdentity,
    InterviewSummary,
    NoteIdentity,
    OpportunityArchiveState,
    OpportunityStage,
    Posting,
    SetOpportunityArchiveStateInput,
    SetUserActivationInput,
    UpdateInterviewInput,
    UpdateNoteInput,
    UpdateOpportunityStageInput,
    UpdatePostingInput,
    UpdateUserInput,
    UserSummary,
    new_connection,
)

from . import write_flows
from .flow import CONNECTION_NAME

ROOT = Path(__file__).parents[5]
sys.path.insert(0, str(ROOT / "conformance/runners/python"))
from connector_scenarios import ExchangeRecorder, load_scenarios  # type: ignore[import-not-found]  # noqa: E402


@pytest.mark.asyncio
async def test_lever_write_flows(tmp_path: Path) -> None:
    """Verify each write and the create send cap through a real Dex Worker."""
    scenarios = {
        case["name"]: case for case in load_scenarios(ROOT / "conformance/connectors/lever/scenarios.json")
    }
    recorder: Any = None

    async def answer(request: httpx.Request) -> httpx.Response:
        response: httpx.Response = await recorder.answer(request)
        return response

    server_address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    reference = ConnectionRef("lever", CONNECTION_NAME)
    credentials = Credentials(SecretString("sample-lever-api-key"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:8848/api"),
            StaticCredentialProvider({reference: credentials}),
            http_client=http_client,
        )
        connection = new_connection(provider, reference)
        create_opportunity = write_flows.CreateOpportunityFlow(connection)
        update_interview = write_flows.UpdateInterviewFlow(connection)
        update_opportunity_stage = write_flows.UpdateOpportunityStageFlow(connection)
        set_archive_state = write_flows.SetOpportunityArchiveStateFlow(connection)
        reactivate_user = write_flows.ReactivateUserFlow(connection)
        flows: list[tuple[dex.Flow[Any], type[object], type[object], str]] = [
            (
                update_opportunity_stage,
                UpdateOpportunityStageInput,
                OpportunityStage,
                "updateOpportunityStage-updated",
            ),
            (
                set_archive_state,
                SetOpportunityArchiveStateInput,
                OpportunityArchiveState,
                "setOpportunityArchiveState-updated",
            ),
            (write_flows.UpdatePostingFlow(connection), UpdatePostingInput, Posting, "updatePosting-updated"),
            (write_flows.UpdateNoteFlow(connection), UpdateNoteInput, NoteIdentity, "updateNote-updated"),
            (write_flows.DeleteNoteFlow(connection), DeleteNoteInput, NoteIdentity, "deleteNote-deleted"),
            (update_interview, UpdateInterviewInput, InterviewSummary, "updateInterview-updated"),
            (
                write_flows.DeleteInterviewFlow(connection),
                DeleteInterviewInput,
                InterviewIdentity,
                "deleteInterview-deleted",
            ),
            (write_flows.UpdateUserFlow(connection), UpdateUserInput, UserSummary, "updateUser-updated"),
            (
                write_flows.DeactivateUserFlow(connection),
                SetUserActivationInput,
                UserSummary,
                "deactivateUser-updated",
            ),
            (reactivate_user, SetUserActivationInput, UserSummary, "reactivateUser-updated"),
            (create_opportunity, CreateOpportunityInput, CreatedOpportunity, "createOpportunity-created"),
            (write_flows.CreatePostingFlow(connection), CreatePostingInput, Posting, "createPosting-created"),
            (write_flows.CreateNoteFlow(connection), CreateNoteInput, NoteIdentity, "createNote-created"),
            (
                write_flows.CreateInterviewFlow(connection),
                CreateInterviewInput,
                InterviewSummary,
                "createInterview-created",
            ),
            (write_flows.CreateUserFlow(connection), CreateUserInput, UserSummary, "createUser-created"),
        ]
        registry = dex.Registry([flow for flow, _, _, _ in flows], allow_async_handlers=True)
        flows.extend(
            (
                (
                    update_opportunity_stage,
                    UpdateOpportunityStageInput,
                    OpportunityStage,
                    "updateOpportunityStage-already-applied",
                ),
                (
                    set_archive_state,
                    SetOpportunityArchiveStateInput,
                    OpportunityArchiveState,
                    "setOpportunityArchiveState-clear",
                ),
                (reactivate_user, SetUserActivationInput, UserSummary, "reactivateUser-conflict-read-back"),
                (update_interview, UpdateInterviewInput, InterviewSummary, "updateInterview-exact-date"),
                (
                    create_opportunity,
                    CreateOpportunityInput,
                    CreatedOpportunity,
                    "createOpportunity-retry-503",
                ),
            )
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
                    flow_id = f"lever-python-{name}-{uuid4().hex}"
                    await client.start_flow(flow, flow_id, flow_input)
                    result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=30)), 40)
                    recorder.assert_complete()
                    assert result.status == dex.FlowStatus.COMPLETED, f"{name}: {result.error_message}"
                    encoded = codecs.resolve(output_type).encode(result.single_output(output_type))
                    assert isinstance(encoded.data, (str, bytes))
                    assert json.loads(encoded.data) == case["expected"]["output"]
                capped = scenarios["createOpportunity-sendCap"]
                recorder = ExchangeRecorder(capped, capped["callId"], "/api")
                request = codecs.resolve(CreateOpportunityInput).decode(
                    dex.Value(dex.WireKind.JSON, json.dumps(capped["input"]))
                )
                flow_id = f"lever-python-create-cap-{uuid4().hex}"
                await client.start_flow(create_opportunity, flow_id, request)
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=30)), 40)
                recorder.assert_complete()
                assert result.status == dex.FlowStatus.FAILED
                assert result.error_message and "uncertain" in result.error_message.lower()
        finally:
            await worker.stop()
            await worker_task
            cache.close()
