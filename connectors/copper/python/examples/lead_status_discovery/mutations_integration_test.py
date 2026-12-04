# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Run Copper writes through a real Dex Worker."""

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

from dex_connectors.copper import (
    Client,
    CompanyMetadata,
    Config,
    CreateCompanyInput,
    CreateLeadInput,
    CreateOpportunityInput,
    CreatePersonInput,
    CreateProjectInput,
    CreateTaskInput,
    Credentials,
    DeleteCompanyInput,
    DeleteCompanyOutput,
    DeleteLeadInput,
    DeleteLeadOutput,
    DeleteOpportunityInput,
    DeleteOpportunityOutput,
    DeletePersonInput,
    DeletePersonOutput,
    DeleteProjectInput,
    DeleteProjectOutput,
    DeleteTaskInput,
    DeleteTaskOutput,
    LeadMetadata,
    OpportunityMetadata,
    PersonMetadata,
    ProjectMetadata,
    TaskMetadata,
    UpdateCompanyInput,
    UpdateLeadInput,
    UpdateOpportunityInput,
    UpdatePersonInput,
    UpdateProjectInput,
    UpdateTaskInput,
    new_connection,
)

from . import limited_flows, safe_flows
from .flow import CONNECTION_NAME

ROOT = Path(__file__).parents[5]
sys.path.insert(0, str(ROOT / "conformance/runners/python"))
from connector_scenarios import ExchangeRecorder, load_scenarios  # type: ignore[import-not-found]  # noqa: E402


@pytest.mark.asyncio
async def test_copper_mutation_flows(tmp_path: Path) -> None:
    """Verify each Copper mutation through a real Dex Worker."""
    scenarios = {
        case["name"]: case for case in load_scenarios(ROOT / "conformance/connectors/copper/scenarios.json")
    }
    recorder: Any = None

    async def answer(request: httpx.Request) -> httpx.Response:
        response: httpx.Response = await recorder.answer(request)
        return response

    server_address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    reference = ConnectionRef("copper", CONNECTION_NAME)
    credentials = Credentials(SecretString("test-token"), SecretString("user@example.com"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:8848/developer_api/v1"),
            StaticCredentialProvider({reference: credentials}),
            http_client=http_client,
        )
        connection = new_connection(provider, reference)
        update_task = safe_flows.UpdateTaskFlow(connection)
        create_task = limited_flows.CreateTaskFlow(connection)
        flows: list[tuple[dex.Flow[Any], type[object], type[object], str]] = [
            (
                safe_flows.UpdateCompanyFlow(connection),
                UpdateCompanyInput,
                CompanyMetadata,
                "updateCompany-success",
            ),
            (
                safe_flows.DeleteCompanyFlow(connection),
                DeleteCompanyInput,
                DeleteCompanyOutput,
                "deleteCompany-success",
            ),
            (
                safe_flows.UpdatePersonFlow(connection),
                UpdatePersonInput,
                PersonMetadata,
                "updatePerson-success",
            ),
            (
                safe_flows.DeletePersonFlow(connection),
                DeletePersonInput,
                DeletePersonOutput,
                "deletePerson-success",
            ),
            (
                update_task,
                UpdateTaskInput,
                TaskMetadata,
                "updateTask-success",
            ),
            (
                safe_flows.DeleteTaskFlow(connection),
                DeleteTaskInput,
                DeleteTaskOutput,
                "deleteTask-success",
            ),
            (
                safe_flows.UpdateProjectFlow(connection),
                UpdateProjectInput,
                ProjectMetadata,
                "updateProject-success",
            ),
            (
                safe_flows.DeleteProjectFlow(connection),
                DeleteProjectInput,
                DeleteProjectOutput,
                "deleteProject-success",
            ),
            (
                safe_flows.UpdateOpportunityFlow(connection),
                UpdateOpportunityInput,
                OpportunityMetadata,
                "updateOpportunity-success",
            ),
            (
                safe_flows.DeleteOpportunityFlow(connection),
                DeleteOpportunityInput,
                DeleteOpportunityOutput,
                "deleteOpportunity-success",
            ),
            (
                safe_flows.UpdateLeadFlow(connection),
                UpdateLeadInput,
                LeadMetadata,
                "updateLead-success",
            ),
            (
                safe_flows.DeleteLeadFlow(connection),
                DeleteLeadInput,
                DeleteLeadOutput,
                "deleteLead-success",
            ),
            (
                limited_flows.CreateCompanyFlow(connection),
                CreateCompanyInput,
                CompanyMetadata,
                "createCompany-success",
            ),
            (
                limited_flows.CreatePersonFlow(connection),
                CreatePersonInput,
                PersonMetadata,
                "createPerson-success",
            ),
            (
                create_task,
                CreateTaskInput,
                TaskMetadata,
                "createTask-success",
            ),
            (
                limited_flows.CreateProjectFlow(connection),
                CreateProjectInput,
                ProjectMetadata,
                "createProject-success",
            ),
            (
                limited_flows.CreateOpportunityFlow(connection),
                CreateOpportunityInput,
                OpportunityMetadata,
                "createOpportunity-success",
            ),
            (
                limited_flows.CreateLeadFlow(connection),
                CreateLeadInput,
                LeadMetadata,
                "createLead-success",
            ),
        ]
        registry = dex.Registry([flow for flow, _, _, _ in flows], allow_async_handlers=True)
        flows.append((update_task, UpdateTaskInput, TaskMetadata, "updateTask-serverFailureThenSuccess"))
        flows.extend(
            [
                (create_task, CreateTaskInput, TaskMetadata, "createTask-unavailableThenSuccess"),
                (create_task, CreateTaskInput, TaskMetadata, "createTask-reaches-send-cap"),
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
                    recorder = ExchangeRecorder(case, case["callId"], "/developer_api/v1")
                    payload = dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                    flow_input = codecs.resolve(input_type).decode(payload)
                    flow_id = f"copper-python-{name}-{uuid4().hex}"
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
