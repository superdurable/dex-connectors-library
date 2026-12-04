# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Run ZendeskSupport management operations through a real Dex Worker."""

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

from dex_connectors.zendesk_support import (
    Client,
    Config,
    CountOrganizationsInput,
    CountOrganizationsOutput,
    CreateOrganizationInput,
    CreateOrganizationOutput,
    CreateUserInput,
    CreateUserOutput,
    Credentials,
    DeleteOrganizationInput,
    DeleteOrganizationOutput,
    DeleteTicketInput,
    DeleteTicketOutput,
    DeleteUserInput,
    DeleteUserOutput,
    GetOrganizationInput,
    GetOrganizationOutput,
    GetOrganizationRelatedInput,
    GetOrganizationRelatedOutput,
    GetTicketFieldInput,
    GetTicketFieldOutput,
    GetUserInput,
    GetUserOutput,
    GetUserRelatedInput,
    GetUserRelatedOutput,
    ListOrganizationsInput,
    ListOrganizationsOutput,
    ListTicketFieldsInput,
    ListTicketFieldsOutput,
    ListTicketsInput,
    ListTicketsOutput,
    ListUserOrganizationsInput,
    ListUserOrganizationsOutput,
    ListUsersInput,
    ListUsersOutput,
    RecoverSuspendedTicketInput,
    RecoverSuspendedTicketOutput,
    SearchUsersInput,
    SearchUsersOutput,
    UpdateOrganizationInput,
    UpdateOrganizationOutput,
    UpdateUserInput,
    UpdateUserOutput,
    new_connection,
)

from .flow import CONNECTION_NAME
from .operations import (
    CountOrganizationsFlow,
    CreateOrganizationFlow,
    CreateUserFlow,
    DeleteOrganizationFlow,
    DeleteTicketFlow,
    DeleteUserFlow,
    GetOrganizationFlow,
    GetOrganizationRelatedFlow,
    GetTicketFieldFlow,
    GetUserFlow,
    GetUserRelatedFlow,
    ListOrganizationsFlow,
    ListTicketFieldsFlow,
    ListTicketsFlow,
    ListUserOrganizationsFlow,
    ListUsersFlow,
    RecoverSuspendedTicketFlow,
    SearchUsersFlow,
    UpdateOrganizationFlow,
    UpdateUserFlow,
)

ROOT = Path(__file__).parents[6]
sys.path.insert(0, str(ROOT / "conformance/runners/python"))
from connector_scenarios import ExchangeRecorder, load_scenarios  # type: ignore[import-not-found]  # noqa: E402


@pytest.mark.asyncio
async def test_zendesk_support_management_flows(tmp_path: Path) -> None:
    """Verify all operation results and bounded Zendesk Support creation through Dex."""
    scenarios = {
        case["name"]: case
        for case in load_scenarios(ROOT / "conformance/connectors/zendesk/support/scenarios.json")
    }
    recorder: Any = None

    async def answer(request: httpx.Request) -> httpx.Response:
        response: httpx.Response = await recorder.answer(request)
        return response

    server_address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    reference = ConnectionRef("zendesk", CONNECTION_NAME)
    credentials = Credentials("agent@acme.example.com", SecretString("zendeskTestToken0123456789abcdef"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(subdomain="acme"),
            StaticCredentialProvider({reference: credentials}),
            http_client=http_client,
            api_base_url="http://127.0.0.1:8848/api/v2",
        )
        connection = new_connection(provider, reference)
        create_user = CreateUserFlow(connection)
        get_user = GetUserFlow(connection)
        list_tickets = ListTicketsFlow(connection)
        update_organization = UpdateOrganizationFlow(connection)
        update_user = UpdateUserFlow(connection)
        flows: list[tuple[dex.Flow[Any], type[object], type[object], str]] = [
            (list_tickets, ListTicketsInput, ListTicketsOutput, "listTickets-success"),
            (DeleteTicketFlow(connection), DeleteTicketInput, DeleteTicketOutput, "deleteTicket-success"),
            (
                RecoverSuspendedTicketFlow(connection),
                RecoverSuspendedTicketInput,
                RecoverSuspendedTicketOutput,
                "recoverSuspendedTicket-success",
            ),
            (
                ListTicketFieldsFlow(connection),
                ListTicketFieldsInput,
                ListTicketFieldsOutput,
                "listTicketFields-success",
            ),
            (
                GetTicketFieldFlow(connection),
                GetTicketFieldInput,
                GetTicketFieldOutput,
                "getTicketField-success",
            ),
            (ListUsersFlow(connection), ListUsersInput, ListUsersOutput, "listUsers-success"),
            (get_user, GetUserInput, GetUserOutput, "getUser-success"),
            (SearchUsersFlow(connection), SearchUsersInput, SearchUsersOutput, "searchUsers-success"),
            (create_user, CreateUserInput, CreateUserOutput, "createUser-success"),
            (update_user, UpdateUserInput, UpdateUserOutput, "updateUser-success"),
            (DeleteUserFlow(connection), DeleteUserInput, DeleteUserOutput, "deleteUser-success"),
            (
                ListOrganizationsFlow(connection),
                ListOrganizationsInput,
                ListOrganizationsOutput,
                "listOrganizations-success",
            ),
            (
                CountOrganizationsFlow(connection),
                CountOrganizationsInput,
                CountOrganizationsOutput,
                "countOrganizations-success",
            ),
            (
                GetOrganizationFlow(connection),
                GetOrganizationInput,
                GetOrganizationOutput,
                "getOrganization-success",
            ),
            (
                GetOrganizationRelatedFlow(connection),
                GetOrganizationRelatedInput,
                GetOrganizationRelatedOutput,
                "getOrganizationRelated-success",
            ),
            (
                ListUserOrganizationsFlow(connection),
                ListUserOrganizationsInput,
                ListUserOrganizationsOutput,
                "listUserOrganizations-success",
            ),
            (
                GetUserRelatedFlow(connection),
                GetUserRelatedInput,
                GetUserRelatedOutput,
                "getUserRelated-success",
            ),
            (
                CreateOrganizationFlow(connection),
                CreateOrganizationInput,
                CreateOrganizationOutput,
                "createOrganization-success",
            ),
            (
                update_organization,
                UpdateOrganizationInput,
                UpdateOrganizationOutput,
                "updateOrganization-success",
            ),
            (
                DeleteOrganizationFlow(connection),
                DeleteOrganizationInput,
                DeleteOrganizationOutput,
                "deleteOrganization-success",
            ),
        ]
        registry = dex.Registry([flow for flow, _, _, _ in flows], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=server_address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=30)
            async with dex.AsyncClient(
                registry, cache, dex.ClientOptions(server_address=server_address)
            ) as client:
                codecs = dex.CodecRegistry()
                exact_flows: list[tuple[dex.Flow[Any], type[object], type[object], str]] = [
                    (get_user, GetUserInput, GetUserOutput, "getUser-exact-int64"),
                    (list_tickets, ListTicketsInput, ListTicketsOutput, "listTickets-exact-int64"),
                    (update_user, UpdateUserInput, UpdateUserOutput, "updateUser-clear-tags"),
                    (
                        update_organization,
                        UpdateOrganizationInput,
                        UpdateOrganizationOutput,
                        "updateOrganization-clear-domains-and-tags",
                    ),
                ]
                for flow, input_type, output_type, name in [*flows, *exact_flows]:
                    case = scenarios[name]
                    recorder = ExchangeRecorder(case, case["callId"], "/api/v2")
                    payload = dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                    flow_input = codecs.resolve(input_type).decode(payload)
                    flow_id = f"zendesk-python-{name}-{uuid4().hex}"
                    await client.start_flow(flow, flow_id, flow_input)
                    result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=30)), 40)
                    recorder.assert_complete()
                    assert result.status == dex.FlowStatus.COMPLETED, f"{name}: {result.error_message}"
                    encoded = codecs.resolve(output_type).encode(result.single_output(output_type))
                    assert isinstance(encoded.data, (str, bytes))
                    assert json.loads(encoded.data) == case["expected"]["output"]
                created = scenarios["createUser-success"]
                unavailable = {**scenarios["createUser-service-unavailable"]["exchanges"][0], "status": 503}
                case = {
                    **created,
                    "exchanges": [unavailable, *created["exchanges"]],
                    "expected": {**created["expected"], "requestCount": 2},
                }
                recorder = ExchangeRecorder(case, case["callId"], "/api/v2")
                request = codecs.resolve(CreateUserInput).decode(
                    dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                )
                flow_id = f"zendesk-create-retry-{uuid4().hex}"
                await client.start_flow(create_user, flow_id, request)
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=30)), 40)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                recorder.assert_complete()

                ambiguous = scenarios["createUser-server-error"]["exchanges"][0]
                uncertain = scenarios["createUser-uncertain-cap"]
                case = {
                    **uncertain,
                    "exchanges": [ambiguous] * 3,
                    "expected": {**uncertain["expected"], "requestCount": 3},
                }
                recorder = ExchangeRecorder(case, case["callId"], "/api/v2")
                flow_id = f"zendesk-create-uncertain-{uuid4().hex}"
                await client.start_flow(create_user, flow_id, request)
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=30)), 40)
                assert result.status == dex.FlowStatus.FAILED
                assert result.error_message and "uncertain" in result.error_message.lower()
                recorder.assert_complete()
        finally:
            await worker.stop()
            await worker_task
            cache.close()
