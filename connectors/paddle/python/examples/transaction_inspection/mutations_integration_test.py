# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Run Paddle writes through a real Dex Worker."""

import asyncio
import json
import os
import sys
from copy import deepcopy
from datetime import timedelta
from pathlib import Path
from typing import Any
from uuid import UUID, uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.paddle import (
    Client,
    Config,
    CreateCustomerInput,
    CreateDiscountInput,
    CreatePriceInput,
    CreateProductInput,
    CreateTransactionInput,
    Credentials,
    CustomerIDInput,
    DiscountIDInput,
    GetTransactionInput,
    PaddleCustomer,
    PaddleDiscount,
    PaddlePrice,
    PaddleProduct,
    PaddleSubscription,
    PriceIDInput,
    ProductIDInput,
    SetNextBillingDateInput,
    TransactionStatus,
    UpdateCustomerInput,
    UpdateDiscountInput,
    UpdatePriceInput,
    UpdateProductInput,
    UpdateTransactionInput,
    new_connection,
)

from . import limited_flows, safe_flows
from .flow import CONNECTION_NAME

ROOT = Path(__file__).parents[5]
sys.path.insert(0, str(ROOT / "conformance/runners/python"))
from connector_scenarios import ExchangeRecorder, load_scenarios  # type: ignore[import-not-found]  # noqa: E402


@pytest.mark.asyncio
async def test_paddle_mutation_flows(tmp_path: Path) -> None:
    """Verify each Paddle mutation through a real Dex Worker."""
    scenarios = {
        case["name"]: case for case in load_scenarios(ROOT / "conformance/connectors/paddle/scenarios.json")
    }
    recorder: Any = None
    active_case: dict[str, Any]

    async def answer(request: httpx.Request) -> httpx.Response:
        nonlocal recorder
        if recorder is None:
            fixture = _fixture_with_call_id(active_case, request.content)
            recorder = ExchangeRecorder(fixture, fixture["callId"], "/api")
        response: httpx.Response = await recorder.answer(request)
        return response

    server_address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    reference = ConnectionRef("paddle", CONNECTION_NAME)
    credentials = Credentials(SecretString("sample-paddle-api-key"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:8848/api"),
            StaticCredentialProvider({reference: credentials}),
            http_client=http_client,
        )
        connection = new_connection(provider, reference)
        set_next_billing_date = safe_flows.SetNextBillingDateFlow(connection)
        create_customer = limited_flows.CreateCustomerFlow(connection)
        create_transaction = limited_flows.CreateTransactionFlow(connection)
        flows: list[tuple[dex.Flow[Any], type[object], type[object], str]] = [
            (
                safe_flows.UpdateCustomerFlow(connection),
                UpdateCustomerInput,
                PaddleCustomer,
                "updateCustomer-updated",
            ),
            (
                safe_flows.ArchiveCustomerFlow(connection),
                CustomerIDInput,
                PaddleCustomer,
                "archiveCustomer-archived",
            ),
            (
                safe_flows.UpdateDiscountFlow(connection),
                UpdateDiscountInput,
                PaddleDiscount,
                "updateDiscount-updated",
            ),
            (
                safe_flows.ArchiveDiscountFlow(connection),
                DiscountIDInput,
                PaddleDiscount,
                "archiveDiscount-archived",
            ),
            (
                safe_flows.UpdateProductFlow(connection),
                UpdateProductInput,
                PaddleProduct,
                "updateProduct-updated",
            ),
            (
                safe_flows.ArchiveProductFlow(connection),
                ProductIDInput,
                PaddleProduct,
                "archiveProduct-archived",
            ),
            (
                safe_flows.UpdatePriceFlow(connection),
                UpdatePriceInput,
                PaddlePrice,
                "updatePrice-updated",
            ),
            (
                safe_flows.ArchivePriceFlow(connection),
                PriceIDInput,
                PaddlePrice,
                "archivePrice-archived",
            ),
            (
                safe_flows.UpdateTransactionFlow(connection),
                UpdateTransactionInput,
                TransactionStatus,
                "updateTransaction-updated",
            ),
            (
                safe_flows.CancelTransactionFlow(connection),
                GetTransactionInput,
                TransactionStatus,
                "cancelTransaction-canceled",
            ),
            (
                set_next_billing_date,
                SetNextBillingDateInput,
                PaddleSubscription,
                "setNextBillingDate-invalid-response",
            ),
            (
                create_customer,
                CreateCustomerInput,
                PaddleCustomer,
                "createCustomer-created",
            ),
            (
                limited_flows.CreateDiscountFlow(connection),
                CreateDiscountInput,
                PaddleDiscount,
                "createDiscount-created",
            ),
            (
                limited_flows.CreateProductFlow(connection),
                CreateProductInput,
                PaddleProduct,
                "createProduct-created",
            ),
            (
                limited_flows.CreatePriceFlow(connection),
                CreatePriceInput,
                PaddlePrice,
                "createPrice-created",
            ),
            (
                create_transaction,
                CreateTransactionInput,
                TransactionStatus,
                "createTransaction-created",
            ),
        ]
        registry = dex.Registry([flow for flow, _, _, _ in flows], allow_async_handlers=True)
        flows.append(
            (
                set_next_billing_date,
                SetNextBillingDateInput,
                PaddleSubscription,
                "setNextBillingDate-serverFailureThenSuccess",
            )
        )
        flows.extend(
            [
                (
                    create_customer,
                    CreateCustomerInput,
                    PaddleCustomer,
                    "createCustomer-read-back-second-page",
                ),
                (
                    create_transaction,
                    CreateTransactionInput,
                    TransactionStatus,
                    "createTransaction-reaches-send-cap",
                ),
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
                    active_case = case
                    recorder = None
                    payload = dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                    flow_input = codecs.resolve(input_type).decode(payload)
                    flow_id = f"paddle-python-{name}-{uuid4().hex}"
                    await client.start_flow(flow, flow_id, flow_input)
                    result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=30)), 40)
                    assert recorder is not None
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


def _fixture_with_call_id(case: dict[str, Any], request_body: bytes) -> dict[str, Any]:
    if case["operation"] not in {"createCustomer", "createDiscount"}:
        return case
    identity = json.loads(request_body)["custom_data"]["dex_connector_call_id"]
    assert UUID(identity).version == 5
    fixture = deepcopy(case)
    for exchange in fixture["exchanges"]:
        marker = exchange.get("requestBody", {}).get("custom_data")
        if marker is not None:
            marker["dex_connector_call_id"] = identity
        exchange["body"] = exchange["body"].replace(case["callId"], identity)
    fixture["callId"] = identity
    return fixture
