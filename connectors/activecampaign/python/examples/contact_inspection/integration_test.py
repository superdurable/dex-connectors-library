# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex Worker and Client verification for the ActiveCampaign Python Flow."""

import asyncio
import json
import os
from collections.abc import Callable
from datetime import timedelta
from pathlib import Path
from typing import TypeVar
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, Receipt, SecretString, StaticCredentialProvider

from dex_connectors.activecampaign import (
    Client,
    Config,
    Connection,
    ContactsPage,
    Credentials,
    ListContactsInput,
    UpsertEcommerceOrderInput,
    new_connection,
)

from .account_contact_inspection import (
    AccountContactInspection,
    AccountContactInspectionFlow,
    AccountContactPageSelection,
)
from .account_inspection import AccountInspection, AccountInspectionFlow, AccountPageSelection
from .commerce_connection_inspection import (
    CommerceConnectionInspection,
    CommerceConnectionInspectionFlow,
    CommerceConnectionPageSelection,
)
from .contact_audience import AudienceSelection, ContactAudience, ContactAudienceFlow
from .contact_membership import ContactMembershipFlow, MembershipSelection
from .deal_inspection import DealInspection, DealInspectionFlow, DealPageSelection
from .deal_note_inspection import DealNoteInspection, DealNoteInspectionFlow, DealNotePageSelection
from .ecommerce_customer_inspection import (
    EcommerceCustomerInspection,
    EcommerceCustomerInspectionFlow,
    EcommerceCustomerPageSelection,
)
from .ecommerce_order_inspection import (
    EcommerceOrderInspection,
    EcommerceOrderInspectionFlow,
    EcommerceOrderPageSelection,
)
from .ecommerce_order_product_inspection import (
    EcommerceOrderProductInspection,
    EcommerceOrderProductInspectionFlow,
    EcommerceOrderProductPageSelection,
)
from .flow import CONNECTION_NAME, ContactInspectionFlow
from .list_inspection import ListInspection, ListInspectionFlow, ListPageSelection
from .resource_creation import CreationRequest, ResourceCreationFlow
from .resource_deletion import DeletionSelection, ResourceDeletionFlow
from .resource_update import ResourceUpdateFlow, UpdateSelection
from .store_order import StoreOrderFlow
from .tag_inspection import TagInspection, TagInspectionFlow, TagPageSelection

StartInput = TypeVar("StartInput")


@pytest.mark.asyncio
async def test_contact_inspection_retries_503(tmp_path: Path) -> None:
    """Run the checked-in Flow across real Dex retry and persistence boundaries."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        if len(requests) == 1:
            return httpx.Response(503)
        return httpx.Response(
            200,
            json={
                "contacts": [
                    {"id": "68", "email": "ada@example.com", "firstName": "Ada", "lastName": "Lovelace"}
                ],
                "meta": {"total": "1"},
            },
        )

    reference = ConnectionRef("activecampaign", CONNECTION_NAME)
    credentials = Credentials(SecretString("synthetic-api-key"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345/api/3"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flow = ContactInspectionFlow(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"activecampaign-python-{uuid4().hex}"
                await client.start_flow(flow, flow_id, ListContactsInput(offset=0, limit=20))
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert result.single_output(ContactsPage).contacts[0].id == "68"
                assert len(requests) == 2
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("resource", "flow_type", "selection", "result_type"),
    [
        (
            "ContactAudience",
            ContactAudienceFlow,
            AudienceSelection(contact_id="68", offset=2, limit=3),
            ContactAudience,
        ),
        (
            "AccountContact",
            AccountContactInspectionFlow,
            AccountContactPageSelection(account_id="2", contact_id="3", limit=3, offset=2),
            AccountContactInspection,
        ),
        (
            "Connection",
            CommerceConnectionInspectionFlow,
            CommerceConnectionPageSelection(service="fooCommerce", external_id="store-1"),
            CommerceConnectionInspection,
        ),
        ("Deal", DealInspectionFlow, DealPageSelection(limit=3, offset=2), DealInspection),
        (
            "EcommerceCustomer",
            EcommerceCustomerInspectionFlow,
            EcommerceCustomerPageSelection(
                connection_id="3", email="person@example.com", external_id="store-customer-1"
            ),
            EcommerceCustomerInspection,
        ),
        (
            "EcommerceOrder",
            EcommerceOrderInspectionFlow,
            EcommerceOrderPageSelection(
                connection_id="3", email="person@example.com", external_id="store-order-1", limit=3, offset=2
            ),
            EcommerceOrderInspection,
        ),
        (
            "EcommerceOrderProduct",
            EcommerceOrderProductInspectionFlow,
            EcommerceOrderProductPageSelection(limit=3, offset=2),
            EcommerceOrderProductInspection,
        ),
        (
            "OrderLines",
            EcommerceOrderProductInspectionFlow,
            EcommerceOrderProductPageSelection(limit=3, offset=2, order_id="1"),
            EcommerceOrderProductInspection,
        ),
        ("Account", AccountInspectionFlow, AccountPageSelection(offset=2, limit=3), AccountInspection),
        ("Tag", TagInspectionFlow, TagPageSelection(offset=2, limit=3), TagInspection),
        ("List", ListInspectionFlow, ListPageSelection(offset=2, limit=3), ListInspection),
        (
            "DealNote",
            DealNoteInspectionFlow,
            DealNotePageSelection(deal_id="46", offset=2, limit=3),
            DealNoteInspection,
        ),
    ],
)
async def test_page_and_detail_through_dex(
    tmp_path: Path,
    resource: str,
    flow_type: Callable[[Connection], dex.Flow[StartInput]],
    selection: StartInput,
    result_type: type[object],
) -> None:
    """Retry only the detail Step and complete an empty page without dispatching a detail read."""
    fixture = Path(
        os.environ.get(
            "CONNECTOR_CONFORMANCE_FIXTURE",
            Path(__file__).resolve().parents[5] / "conformance/connectors/activecampaign/scenarios.json",
        )
    )
    recordings = {s["name"]: s for s in json.loads(fixture.read_text())["scenarios"]}
    is_audience = resource == "ContactAudience"
    page_scenario = recordings[
        "listContactListMemberships-success"
        if is_audience
        else "listProductsForEcommerceOrder-success"
        if resource == "OrderLines"
        else f"list{resource}s-success"
    ]
    page = page_scenario["exchanges"][0]
    detail = recordings[
        "listContactTags-success"
        if is_audience
        else "getEcommerceOrderProduct-success"
        if resource == "OrderLines"
        else f"get{resource}-success"
    ]
    calls = []
    empty_page = False

    def answer(request: httpx.Request) -> httpx.Response:
        calls.append(request.url.path)
        assert request.headers["Api-Token"] == "synthetic-api-key"
        if request.url.path == "/api/3" + page["path"]:
            assert dict(request.url.params) == {k: v[0] for k, v in page["query"].items()}
            body = json.loads(page["body"])
            if empty_page:
                body["ecomOrderProducts" if resource == "OrderLines" else page["path"].lstrip("/")] = []
            return httpx.Response(200, json=body)
        assert request.url.path == "/api/3" + detail["exchanges"][0]["path"]
        return httpx.Response(503 if len(calls) == 2 else 200, content=detail["exchanges"][0]["body"])

    reference = ConnectionRef("activecampaign", CONNECTION_NAME)
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345/api/3"),
            StaticCredentialProvider({reference: Credentials(SecretString("synthetic-api-key"))}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flow = flow_type(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                for empty_page in (False, True):
                    calls.clear()
                    flow_id = f"activecampaign-{uuid4().hex}"
                    await client.start_flow(flow, flow_id, selection)
                    outcome = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=30)), 35)
                    assert outcome.status == dex.FlowStatus.COMPLETED, outcome.error_message
                    result = outcome.single_output(result_type)
                    if is_audience:
                        memberships = dict(page_scenario["expected"]["output"])
                        if empty_page:
                            memberships["memberships"] = []
                        expected = {"memberships": memberships, "tags": detail["expected"]["output"]}
                    else:
                        expected = {"record": None if empty_page else detail["expected"]["output"]}
                    encoded = dex.CodecRegistry().resolve(result_type).encode(result).data
                    assert isinstance(encoded, str)
                    assert json.loads(encoded) == expected
                    expected_calls = ["/api/3" + page["path"]]
                    if is_audience or not empty_page:
                        expected_calls.extend(["/api/3" + detail["exchanges"][0]["path"]] * 2)
                    assert calls == expected_calls
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("resource", "collection"),
    [
        ("account", "accounts"),
        ("accountContact", "accountContacts"),
        ("connection", "connections"),
        ("deal", "deals"),
        ("ecommerceCustomer", "ecomCustomers"),
        ("tag", "tags"),
    ],
)
async def test_deletion_receipt_after_ambiguous_retry(tmp_path: Path, resource: str, collection: str) -> None:
    """A later 404 after dispatch remains retryable until absence is confirmed by success."""
    calls = []

    def answer(request: httpx.Request) -> httpx.Response:
        calls.append((request.method, request.url.path))
        assert request.headers["Api-Token"] == "synthetic-api-key"
        assert not request.content
        if len(calls) == 1:
            return httpx.Response(503)
        if len(calls) == 2:
            return httpx.Response(404, json={"errors": ["absent"]})
        return httpx.Response(200, json={})

    reference = ConnectionRef("activecampaign", CONNECTION_NAME)
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345/api/3"),
            StaticCredentialProvider({reference: Credentials(SecretString("synthetic-api-key"))}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flow = ResourceDeletionFlow(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"activecampaign-delete-{uuid4().hex}"
                await client.start_flow(flow, flow_id, DeletionSelection(resource, "718"))
                outcome = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=40)), 45)
                assert outcome.status == dex.FlowStatus.COMPLETED, outcome.error_message
                assert outcome.single_output(str) == "718"
                assert calls == [("DELETE", f"/api/3/{collection}/718")] * 3
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("operation", "resource", "id_field", "input_field", "envelope", "wire_field"),
    [
        ("updateAccount", "account", "accountId", "name", "account", "name"),
        ("updateAccountContact", "accountContact", "associationId", "jobTitle", "accountContact", "jobTitle"),
        ("updateConnection", "connection", "connectionId", "name", "connection", "name"),
        ("updateContact", "contact", "contactId", "firstName", "contact", "firstName"),
        ("syncContact", "contactByEmail", "", "email", "contact", "email"),
        ("updateDeal", "deal", "dealId", "title", "deal", "title"),
        ("updateDealNote", "dealNote", "dealId", "text", "note", "note"),
        (
            "updateEcommerceCustomer",
            "ecommerceCustomer",
            "customerId",
            "externalId",
            "ecomCustomer",
            "externalid",
        ),
        ("updateTag", "tag", "tagId", "name", "tag", "tag"),
    ],
)
async def test_replacement_receipt_after_retry(
    tmp_path: Path,
    operation: str,
    resource: str,
    id_field: str,
    input_field: str,
    envelope: str,
    wire_field: str,
) -> None:
    """Retry identical absolute field values and complete with the confirmed provider identity."""
    fixture = Path(
        os.environ.get(
            "CONNECTOR_CONFORMANCE_FIXTURE",
            Path(__file__).resolve().parents[5] / "conformance/connectors/activecampaign/scenarios.json",
        )
    )
    recordings = {s["name"]: s for s in json.loads(fixture.read_text())["scenarios"]}
    scenario = recordings[operation + "-success"]
    exchange = scenario["exchanges"][0]
    source = scenario["input"]
    selection = UpdateSelection(
        resource,
        source[input_field],
        source.get(id_field, ""),
        source.get("noteId", ""),
        source.get("description", ""),
    )
    fields = {wire_field: selection.replacement}
    if resource == "tag":
        fields.update(tagType="contact", description=source["description"])
    calls = []

    def answer(request: httpx.Request) -> httpx.Response:
        calls.append((request.method, request.url.path, json.loads(request.content)))
        assert request.headers["Api-Token"] == "synthetic-api-key"
        assert request.headers["Content-Type"] == "application/json"
        assert "Idempotency-Key" not in request.headers
        if len(calls) == 1:
            return httpx.Response(503)
        return httpx.Response(exchange["status"], content=exchange["body"])

    reference = ConnectionRef("activecampaign", CONNECTION_NAME)
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345/api/3"),
            StaticCredentialProvider({reference: Credentials(SecretString("synthetic-api-key"))}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flow = ResourceUpdateFlow(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"activecampaign-write-{uuid4().hex}"
                await client.start_flow(flow, flow_id, selection)
                outcome = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=40)), 45)
                assert outcome.status == dex.FlowStatus.COMPLETED, outcome.error_message
                receipt = outcome.single_output(Receipt)
                assert receipt.call_id and str(receipt.call_id) == str(receipt.idempotency_key)
                assert receipt.provider == "activecampaign"
                assert receipt.provider_object_id == scenario["expected"]["output"]["id"]
                assert receipt.observed_at
                assert calls == [(exchange["method"], "/api/3" + exchange["path"], {envelope: fields})] * 2
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "scenario_name",
    [
        "upsertEcommerceOrder-omit-lines",
        "upsertEcommerceOrder-empty-lines",
        "upsertEcommerceOrder-multiple-escaped-lines",
        "upsertEcommerceOrder-temporary-then-confirmed",
        "upsertEcommerceOrder-unproven-then-confirmed",
        "createAccount-server-retry-confirmed",
        "createAccountContact-server-retry-confirmed",
        "createConnection-server-retry-confirmed",
        "createDeal-server-retry-confirmed",
        "createDealNote-server-retry-confirmed",
        "createEcommerceCustomer-server-retry-confirmed",
        "createTag-server-retry-confirmed",
        "createDeal-maximum-value",
        "createAccount-response-lost-then-confirmed",
        "applyTagToContact-success",
        "removeTagFromContact-success",
        "subscribeContactToList-already-at-target",
        "unsubscribeContactFromList-already-absent",
        "subscribeContactToList-recover-after-500",
        "unsubscribeContactFromList-recover-after-503",
    ],
)
async def test_mutation_receipt(tmp_path: Path, scenario_name: str) -> None:
    """Compare requests across real Dex attempts and inspect the final receipt."""
    fixture = Path(
        os.environ.get(
            "CONNECTOR_CONFORMANCE_FIXTURE",
            Path(__file__).resolve().parents[5] / "conformance/connectors/activecampaign/scenarios.json",
        )
    )
    recordings = {s["name"]: s for s in json.loads(fixture.read_text())["scenarios"]}
    scenario = recordings[scenario_name]
    source = scenario["input"]
    calls: list[tuple[str, str, dict[str, str], object]] = []

    def answer(request: httpx.Request) -> httpx.Response:
        exchange = scenario["exchanges"][len(calls)]
        calls.append(
            (
                request.method,
                request.url.path,
                dict(request.url.params),
                json.loads(request.content) if request.content else None,
            )
        )
        assert request.headers["Api-Token"] == "synthetic-api-key"
        assert "Idempotency-Key" not in request.headers
        return httpx.Response(exchange["status"], content=exchange.get("body", ""))

    reference = ConnectionRef("activecampaign", CONNECTION_NAME)
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345/api/3"),
            StaticCredentialProvider({reference: Credentials(SecretString("synthetic-api-key"))}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flow: ResourceCreationFlow | ContactMembershipFlow | StoreOrderFlow
        if scenario["operation"] == "upsertEcommerceOrder":
            flow = StoreOrderFlow(connection)
            selection = (
                dex.CodecRegistry()
                .resolve(UpsertEcommerceOrderInput)
                .decode(dex.Value(dex.WireKind.JSON, json.dumps(source)))
            )
        elif scenario["operation"].startswith("create"):
            flow = ResourceCreationFlow(connection)
            selection = (
                dex.CodecRegistry()
                .resolve(CreationRequest)
                .decode(dex.Value(dex.WireKind.JSON, json.dumps({scenario["operation"]: source})))
            )
        else:
            flow = ContactMembershipFlow(connection)
            selection = MembershipSelection(
                scenario["operation"], source["contactId"], source.get("listId") or source["tagId"]
            )
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"activecampaign-write-{uuid4().hex}"
                await client.start_flow(flow, flow_id, selection)
                outcome = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=40)), 45)
                assert outcome.status == dex.FlowStatus.COMPLETED, outcome.error_message
                receipt = outcome.single_output(Receipt)
                assert receipt.call_id and str(receipt.call_id) == str(receipt.idempotency_key)
                assert receipt.provider == "activecampaign"
                output = scenario["expected"]["output"]
                expected_id = (
                    output["id"]
                    if "id" in output
                    else output.get("associationId", output.get("storeOrderId"))
                )
                if expected_id is None:
                    expected_id = source["contactId"] + ":" + (source.get("listId") or source["tagId"])
                assert receipt.provider_object_id == expected_id
                assert calls == [
                    (
                        e["method"],
                        "/api/3" + e["path"],
                        {k: v[0] for k, v in e.get("query", {}).items()},
                        e.get("requestBody"),
                    )
                    for e in scenario["exchanges"]
                ]
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
