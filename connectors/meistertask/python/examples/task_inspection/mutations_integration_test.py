# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Run MeisterTask writes through a real Dex Worker."""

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

from dex_connectors.meistertask import (
    AddTaskLabelInput,
    ChecklistItemSummary,
    ChecklistSummary,
    Client,
    CommentSummary,
    Config,
    CreateChecklistItemInput,
    CreateCommentInput,
    CreateProjectInput,
    CreateSectionInput,
    CreateTaskChecklistInput,
    CreateTaskInput,
    Credentials,
    DeleteChecklistInput,
    DeleteChecklistItemInput,
    DeleteCommentInput,
    DeletedChecklist,
    DeletedChecklistItem,
    DeletedComment,
    ProjectSummary,
    RemovedTaskLabel,
    RemoveTaskLabelInput,
    SectionSummary,
    TaskLabelSummary,
    TaskSummary,
    UpdateChecklistInput,
    UpdateChecklistItemInput,
    UpdateProjectInput,
    UpdateSectionInput,
    UpdateTaskInput,
    new_connection,
)

from . import limited_flows, safe_flows
from .flow import CONNECTION_NAME

ROOT = Path(__file__).parents[5]
sys.path.insert(0, str(ROOT / "conformance/runners/python"))
from connector_scenarios import ExchangeRecorder, load_scenarios  # type: ignore[import-not-found]  # noqa: E402


@pytest.mark.asyncio
async def test_meistertask_mutation_flows(tmp_path: Path) -> None:
    """Verify each MeisterTask mutation through a real Dex Worker."""
    scenarios = {
        case["name"]: case
        for case in load_scenarios(ROOT / "conformance/connectors/meistertask/scenarios.json")
    }
    recorder: Any = None

    async def answer(request: httpx.Request) -> httpx.Response:
        response: httpx.Response = await recorder.answer(request)
        return response

    server_address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    reference = ConnectionRef("meistertask", CONNECTION_NAME)
    credentials = Credentials(SecretString("sample-meistertask-api-token"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:8848/api"),
            StaticCredentialProvider({reference: credentials}),
            http_client=http_client,
        )
        connection = new_connection(provider, reference)
        update_task = safe_flows.UpdateTaskFlow(connection)
        create_task = limited_flows.CreateTaskFlow(connection)
        flows: list[tuple[dex.Flow[Any], type[object], type[object], str]] = [
            (
                safe_flows.UpdateChecklistItemFlow(connection),
                UpdateChecklistItemInput,
                ChecklistItemSummary,
                "updateChecklistItem-success",
            ),
            (
                safe_flows.DeleteChecklistItemFlow(connection),
                DeleteChecklistItemInput,
                DeletedChecklistItem,
                "deleteChecklistItem-success",
            ),
            (
                safe_flows.UpdateChecklistFlow(connection),
                UpdateChecklistInput,
                ChecklistSummary,
                "updateChecklist-success",
            ),
            (
                safe_flows.DeleteChecklistFlow(connection),
                DeleteChecklistInput,
                DeletedChecklist,
                "deleteChecklist-success",
            ),
            (
                safe_flows.RemoveTaskLabelFlow(connection),
                RemoveTaskLabelInput,
                RemovedTaskLabel,
                "removeTaskLabel-success",
            ),
            (
                safe_flows.DeleteCommentFlow(connection),
                DeleteCommentInput,
                DeletedComment,
                "deleteComment-success",
            ),
            (
                safe_flows.UpdateSectionFlow(connection),
                UpdateSectionInput,
                SectionSummary,
                "updateSection-success",
            ),
            (
                safe_flows.UpdateProjectFlow(connection),
                UpdateProjectInput,
                ProjectSummary,
                "updateProject-success",
            ),
            (
                update_task,
                UpdateTaskInput,
                TaskSummary,
                "updateTask-updated",
            ),
            (
                limited_flows.CreateChecklistItemFlow(connection),
                CreateChecklistItemInput,
                ChecklistItemSummary,
                "createChecklistItem-success",
            ),
            (
                limited_flows.CreateTaskChecklistFlow(connection),
                CreateTaskChecklistInput,
                ChecklistSummary,
                "createTaskChecklist-success",
            ),
            (
                limited_flows.AddTaskLabelFlow(connection),
                AddTaskLabelInput,
                TaskLabelSummary,
                "addTaskLabel-success",
            ),
            (
                limited_flows.CreateCommentFlow(connection),
                CreateCommentInput,
                CommentSummary,
                "createComment-success",
            ),
            (
                limited_flows.CreateSectionFlow(connection),
                CreateSectionInput,
                SectionSummary,
                "createSection-success",
            ),
            (
                limited_flows.CreateProjectFlow(connection),
                CreateProjectInput,
                ProjectSummary,
                "createProject-success",
            ),
            (
                create_task,
                CreateTaskInput,
                TaskSummary,
                "createTask-created",
            ),
        ]
        registry = dex.Registry([flow for flow, _, _, _ in flows], allow_async_handlers=True)
        flows.append((update_task, UpdateTaskInput, TaskSummary, "updateTask-serverFailureThenSuccess"))
        flows.extend(
            [
                (create_task, CreateTaskInput, TaskSummary, "createTask-unavailableThenSuccess"),
                (create_task, CreateTaskInput, TaskSummary, "createTask-uncertain"),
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
                    flow_id = f"meistertask-python-{name}-{uuid4().hex}"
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
