# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Run Square writes through a real Dex Worker."""

import asyncio
import json
import os
import sys
from copy import deepcopy
from datetime import timedelta
from hashlib import sha256
from pathlib import Path
from typing import Any
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import Call, ConnectionRef, SecretString

from dex_connectors.square import (
    CancelInvoiceInput,
    CancelPaymentInput,
    CatalogObject,
    Client,
    CompletePaymentInput,
    Config,
    CreateCustomerInput,
    CreateInvoiceInput,
    CreateOrderInput,
    CreatePaymentInput,
    Credentials,
    Customer,
    DeleteCatalogObjectInput,
    DeleteCustomerInput,
    DeletedCatalogObjects,
    DeletedCustomer,
    DeletedInvoice,
    DeleteInvoiceInput,
    InventoryCounts,
    Invoice,
    Order,
    Payment,
    PublishInvoiceInput,
    Refund,
    RefundPaymentInput,
    SetInventoryPhysicalCountInput,
    UpdateCustomerInput,
    UpdateInvoiceInput,
    UpdateOrderInput,
    UpdatePaymentInput,
    UpsertCatalogObjectInput,
    new_connection,
)

from . import payment_writes as flows
from . import resource_writes
from .flow import CONNECTION_NAME

ROOT = Path(__file__).parents[5]
sys.path.insert(0, str(ROOT / "conformance/runners/python"))
from connector_scenarios import ExchangeRecorder, load_scenarios  # type: ignore[import-not-found]  # noqa: E402


@pytest.mark.asyncio
async def test_square_writes(tmp_path: Path) -> None:
    """Verify every Square write through a real Dex Worker."""
    scenarios = {
        case["name"]: case for case in load_scenarios(ROOT / "conformance/connectors/square/scenarios.json")
    }
    recorder: Any = None

    async def answer(request: httpx.Request) -> httpx.Response:
        response: httpx.Response = await recorder.answer(request)
        return response

    server_address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    reference = ConnectionRef("square", CONNECTION_NAME)
    credentials = Credentials(SecretString("test-token"))
    flow_call_id: str | None = None
    case: dict[str, Any] = {}

    class RecordingCredentials:
        async def resolve(self, call: Call) -> Credentials:
            nonlocal recorder, flow_call_id
            if flow_call_id is None:
                flow_call_id = str(call.id)
                recorded = deepcopy(case)
                key = (
                    flow_call_id
                    if case["operation"] == "setInventoryPhysicalCount"
                    else "dex-" + sha256(flow_call_id.encode()).hexdigest()[:40]
                )
                for exchange in recorded["exchanges"]:
                    payload = exchange.get("requestBody", {})
                    if "idempotency_key" in payload:
                        payload["idempotency_key"] = key
                recorder = ExchangeRecorder(recorded, flow_call_id, "")
            else:
                assert str(call.id) == flow_call_id
            return credentials

    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:8848"),
            RecordingCredentials(),
            http_client=http_client,
        )
        connection = new_connection(provider, reference)
        create_payment = flows.CreatePaymentFlow(connection)
        cancel_payment = flows.CancelPaymentFlow(connection)
        complete_payment = flows.CompletePaymentFlow(connection)
        update_order = resource_writes.UpdateOrderFlow(connection)
        set_inventory_physical_count = resource_writes.SetInventoryPhysicalCountFlow(connection)
        delete_customer = resource_writes.DeleteCustomerFlow(connection)
        checks: list[tuple[dex.Flow[Any], type[object], type[object], str]] = [
            (create_payment, CreatePaymentInput, Payment, "createPayment-success"),
            (flows.UpdatePaymentFlow(connection), UpdatePaymentInput, Payment, "updatePayment-success"),
            (cancel_payment, CancelPaymentInput, Payment, "cancelPayment-success"),
            (complete_payment, CompletePaymentInput, Payment, "completePayment-success"),
            (flows.RefundPaymentFlow(connection), RefundPaymentInput, Refund, "refundPayment-success"),
            (
                resource_writes.CreateCustomerFlow(connection),
                CreateCustomerInput,
                Customer,
                "createCustomer-success",
            ),
            (
                resource_writes.UpdateCustomerFlow(connection),
                UpdateCustomerInput,
                Customer,
                "updateCustomer-success",
            ),
            (delete_customer, DeleteCustomerInput, DeletedCustomer, "deleteCustomer-success"),
            (resource_writes.CreateOrderFlow(connection), CreateOrderInput, Order, "createOrder-success"),
            (update_order, UpdateOrderInput, Order, "updateOrder-success"),
            (
                resource_writes.UpsertCatalogObjectFlow(connection),
                UpsertCatalogObjectInput,
                CatalogObject,
                "upsertCatalogObject-success",
            ),
            (
                resource_writes.DeleteCatalogObjectFlow(connection),
                DeleteCatalogObjectInput,
                DeletedCatalogObjects,
                "deleteCatalogObject-success",
            ),
            (
                resource_writes.CreateInvoiceFlow(connection),
                CreateInvoiceInput,
                Invoice,
                "createInvoice-success",
            ),
            (
                resource_writes.UpdateInvoiceFlow(connection),
                UpdateInvoiceInput,
                Invoice,
                "updateInvoice-success",
            ),
            (
                resource_writes.PublishInvoiceFlow(connection),
                PublishInvoiceInput,
                Invoice,
                "publishInvoice-success",
            ),
            (
                resource_writes.CancelInvoiceFlow(connection),
                CancelInvoiceInput,
                Invoice,
                "cancelInvoice-success",
            ),
            (
                resource_writes.DeleteInvoiceFlow(connection),
                DeleteInvoiceInput,
                DeletedInvoice,
                "deleteInvoice-success",
            ),
            (
                set_inventory_physical_count,
                SetInventoryPhysicalCountInput,
                InventoryCounts,
                "setInventoryPhysicalCount-success",
            ),
        ]
        registry = dex.Registry([flow for flow, _, _, _ in checks], allow_async_handlers=True)
        checks.extend(
            [
                (create_payment, CreatePaymentInput, Payment, "createPayment-unavailableThenCreated"),
                (cancel_payment, CancelPaymentInput, Payment, "cancelPayment-lostReplyThenConfirmed"),
                (complete_payment, CompletePaymentInput, Payment, "completePayment-lostReplyThenConfirmed"),
                (update_order, UpdateOrderInput, Order, "updateOrder-staleThenConfirmed"),
                (
                    set_inventory_physical_count,
                    SetInventoryPhysicalCountInput,
                    InventoryCounts,
                    "setInventoryPhysicalCount-zeroWithFractionalTime",
                ),
                (delete_customer, DeleteCustomerInput, DeletedCustomer, "deleteCustomer-noContent"),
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
                for flow, input_type, output_type, name in checks:
                    case = scenarios[name]
                    flow_call_id = None
                    payload = dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                    flow_input = codecs.resolve(input_type).decode(payload)
                    flow_id = f"square-python-{name}-{uuid4().hex}"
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
