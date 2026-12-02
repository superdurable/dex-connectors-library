# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Run Eventbrite management operations through a real Dex Worker."""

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

from dex_connectors.eventbrite import (
    AttendeesPage,
    CancelEventInput,
    Client,
    Config,
    CopyEventInput,
    CreateEventInput,
    CreateTicketClassInput,
    Credentials,
    DeletedEvent,
    DeleteEventInput,
    EventMetadata,
    GetEventInput,
    GetOrderInput,
    GetTicketClassInput,
    ListAttendeesByEventInput,
    ListAttendeesByOrganizationInput,
    ListOrdersByEventInput,
    ListOrdersByOrganizationInput,
    ListTicketClassesInput,
    OrderMetadata,
    OrdersPage,
    PublishEventInput,
    TicketClassesPage,
    TicketClassMetadata,
    UnpublishEventInput,
    UpdateEventInput,
    UpdateTicketClassInput,
    new_connection,
)

from .operations import (
    CONNECTION_NAME,
    CancelEventFlow,
    CopyEventFlow,
    CreateEventFlow,
    CreateTicketClassFlow,
    DeleteEventFlow,
    GetEventFlow,
    GetOrderFlow,
    GetTicketClassFlow,
    ListAttendeesByEventFlow,
    ListAttendeesByOrganizationFlow,
    ListOrdersByEventFlow,
    ListOrdersByOrganizationFlow,
    ListTicketClassesFlow,
    PublishEventFlow,
    UnpublishEventFlow,
    UpdateEventFlow,
    UpdateTicketClassFlow,
)

ROOT = Path(__file__).parents[5]
sys.path.insert(0, str(ROOT / "conformance/runners/python"))
from connector_scenarios import ExchangeRecorder, load_scenarios  # type: ignore[import-not-found]  # noqa: E402


@pytest.mark.asyncio
async def test_eventbrite_management_flows(tmp_path: Path) -> None:
    """Verify all operation results and bounded Eventbrite creation through Dex."""
    scenarios = {
        case["name"]: case
        for case in load_scenarios(ROOT / "conformance/connectors/eventbrite/scenarios.json")
    }
    recorder: Any = None

    async def answer(request: httpx.Request) -> httpx.Response:
        response: httpx.Response = await recorder.answer(request)
        return response

    server_address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    reference = ConnectionRef("eventbrite", CONNECTION_NAME)
    credentials = Credentials(SecretString("test-token"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(
                base_url="http://127.0.0.1:8848/v3",
            ),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        create_ticket = CreateTicketClassFlow(connection)
        organization_orders = ListOrdersByOrganizationFlow(connection)
        publish_event = PublishEventFlow(connection)
        flows: list[tuple[dex.Flow[Any], type[object], type[object], str]] = [
            (GetEventFlow(connection), GetEventInput, EventMetadata, "getEvent-success"),
            (publish_event, PublishEventInput, EventMetadata, "publishEvent-success"),
            (CreateEventFlow(connection), CreateEventInput, EventMetadata, "createEvent-success"),
            (CopyEventFlow(connection), CopyEventInput, EventMetadata, "copyEvent-success"),
            (UpdateEventFlow(connection), UpdateEventInput, EventMetadata, "updateEvent-success"),
            (UnpublishEventFlow(connection), UnpublishEventInput, EventMetadata, "unpublishEvent-success"),
            (CancelEventFlow(connection), CancelEventInput, EventMetadata, "cancelEvent-success"),
            (DeleteEventFlow(connection), DeleteEventInput, DeletedEvent, "deleteEvent-success"),
            (
                ListAttendeesByEventFlow(connection),
                ListAttendeesByEventInput,
                AttendeesPage,
                "listAttendeesByEvent-success",
            ),
            (
                ListAttendeesByOrganizationFlow(connection),
                ListAttendeesByOrganizationInput,
                AttendeesPage,
                "listAttendeesByOrganization-success",
            ),
            (GetOrderFlow(connection), GetOrderInput, OrderMetadata, "getOrder-success"),
            (
                ListOrdersByEventFlow(connection),
                ListOrdersByEventInput,
                OrdersPage,
                "listOrdersByEvent-success",
            ),
            (
                organization_orders,
                ListOrdersByOrganizationInput,
                OrdersPage,
                "listOrdersByOrganization-success",
            ),
            (
                GetTicketClassFlow(connection),
                GetTicketClassInput,
                TicketClassMetadata,
                "getTicketClass-success",
            ),
            (
                ListTicketClassesFlow(connection),
                ListTicketClassesInput,
                TicketClassesPage,
                "listTicketClasses-success",
            ),
            (
                UpdateTicketClassFlow(connection),
                UpdateTicketClassInput,
                TicketClassMetadata,
                "updateTicketClass-success",
            ),
            (create_ticket, CreateTicketClassInput, TicketClassMetadata, "createTicketClass-success"),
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
                    (
                        organization_orders,
                        ListOrdersByOrganizationInput,
                        OrdersPage,
                        "listOrdersByOrganization-exact-int64",
                    ),
                    (
                        create_ticket,
                        CreateTicketClassInput,
                        TicketClassMetadata,
                        "createTicketClass-exact-int64",
                    ),
                ]
                for flow, input_type, output_type, name in [*flows, *exact_flows]:
                    case = scenarios[name]
                    recorder = ExchangeRecorder(case, case["callId"], "/v3")
                    payload = dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                    flow_input = codecs.resolve(input_type).decode(payload)
                    flow_id = f"eventbrite-python-{name}-{uuid4().hex}"
                    await client.start_flow(flow, flow_id, flow_input)
                    result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=30)), 40)
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    encoded = codecs.resolve(output_type).encode(result.single_output(output_type))
                    assert isinstance(encoded.data, (str, bytes))
                    assert json.loads(encoded.data) == case["expected"]["output"]
                    recorder.assert_complete()
                publication = scenarios["publishEvent-success"]
                ambiguous = scenarios["publishEvent-postServerUnavailable"]["exchanges"][-1]
                already_live = scenarios["publishEvent-alreadyLive"]["exchanges"][0]
                case = {
                    **publication,
                    "exchanges": [publication["exchanges"][0], ambiguous, already_live],
                    "expected": {**publication["expected"], "requestCount": 3},
                }
                recorder = ExchangeRecorder(case, case["callId"], "/v3")
                flow_id = f"eventbrite-publish-recovery-{uuid4().hex}"
                await client.start_flow(publish_event, flow_id, PublishEventInput(case["input"]["eventId"]))
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=30)), 40)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                recorder.assert_complete()

                case = scenarios["createTicketClass-sendCap"]
                recorder = ExchangeRecorder(case, case["callId"], "/v3")
                request = codecs.resolve(CreateTicketClassInput).decode(
                    dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                )
                flow_id = f"eventbrite-ticket-uncertain-{uuid4().hex}"
                await client.start_flow(create_ticket, flow_id, request)
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=30)), 40)
                assert result.status == dex.FlowStatus.FAILED
                assert result.error_message and "uncertain" in result.error_message.lower()
                recorder.assert_complete()
        finally:
            await worker.stop()
            await worker_task
            cache.close()
