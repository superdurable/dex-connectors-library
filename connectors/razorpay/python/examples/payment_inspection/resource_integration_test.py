# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex coverage for the Razorpay resource and tracking Flows."""

import asyncio
import json
import os
import re
from datetime import timedelta
from pathlib import Path
from typing import Any
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.razorpay import (
    CancelPaymentLinkInput,
    CapturePaymentInput,
    Client,
    Config,
    CreateNormalRefundInput,
    CreateOrderInput,
    CreatePaymentLinkInput,
    Credentials,
    GetOrderInput,
    GetPaymentLinkInput,
    GetRefundInput,
    ListOrdersInput,
    ListPaymentLinksInput,
    ListPaymentsInput,
    ListRefundsInput,
    OrderPage,
    OrderSummary,
    PaymentLinkPage,
    PaymentLinkSummary,
    PaymentPage,
    PaymentStatus,
    RefundPage,
    RefundStatus,
    new_connection,
)

from .operations import (
    CONNECTION_NAME,
    CancelPaymentLinkFlow,
    CapturePaymentFlow,
    CreateNormalRefundFlow,
    CreateOrderFlow,
    CreatePaymentLinkFlow,
    GetOrderFlow,
    GetPaymentLinkFlow,
    GetRefundFlow,
    ListOrdersFlow,
    ListPaymentLinksFlow,
    ListPaymentsFlow,
    ListRefundsFlow,
)


@pytest.mark.asyncio
async def test_razorpay_resource_flows(tmp_path: Path) -> None:
    """Replay provider requests from a Dex Worker, including a creation retry."""
    fixture_path = Path(__file__).parents[5] / "conformance/connectors/razorpay/scenarios.json"
    scenarios = json.loads(fixture_path.read_text())["scenarios"]
    sample_names = {
        "listPaymentLinks": "listPaymentLinks-success",
        "getPaymentLink": "getPaymentLink-success",
        "createPaymentLink": "createPaymentLink-success",
        "cancelPaymentLink": "cancelPaymentLink-success",
        "listRefunds": "listRefunds-listed",
        "getRefund": "getRefund-found",
        "createNormalRefund": "createNormalRefund-created",
        "listPayments": "listPayments-listed",
        "capturePayment": "capturePayment-captured",
        "listOrders": "listOrders-listed",
        "getOrder": "getOrder-found",
        "createOrder": "createOrder-large-amount-created",
    }
    cases = {case["operation"]: case for case in scenarios if case["name"] in sample_names.values()}
    replies = {}
    retry_targets = {"/api/orders": 503, "/api/payments/pay_DG4ZdRK8ZnXC3k/refund": 409}
    stable_keys: dict[str, str] = {}
    received: list[tuple[str, str]] = []
    for case in cases.values():
        exchange = case["exchanges"][0]
        replies[exchange["method"], "/api" + exchange["path"]] = exchange

    def answer(request: httpx.Request) -> httpx.Response:
        target = (request.method, request.url.path)
        exchange = replies[target]
        for header, values in exchange["requestHeaders"].items():
            if header.lower() == "x-refund-idempotency":
                refund_key = request.headers[header]
                assert re.fullmatch(r"[0-9a-f-]{36}", refund_key)
                assert stable_keys.setdefault("refund_key", refund_key) == refund_key
            else:
                assert request.headers.get_list(header) == values
        assert sorted(request.url.params.multi_items()) == sorted(
            (name, value) for name, values in exchange.get("query", {}).items() for value in values
        )
        payload = json.loads(request.content) if request.content else None
        expected_body = exchange.get("requestBody")
        response_body = exchange["body"]
        if payload is not None:
            for field in ("receipt", "reference_id"):
                if field in payload and expected_body and field in expected_body:
                    key = payload[field]
                    assert re.fullmatch(r"dex_[0-9a-f]{32}", key)
                    assert stable_keys.setdefault(field, key) == key
                    response_body = response_body.replace(expected_body[field], key)
                    expected_body = {**expected_body, field: key}
        assert payload == expected_body
        received.append(target)
        if target[0] == "POST" and target[1] in retry_targets and received.count(target) == 1:
            return httpx.Response(retry_targets[target[1]])
        return httpx.Response(exchange["status"], headers=exchange["headers"], content=response_body)

    server_address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    reference = ConnectionRef("razorpay", CONNECTION_NAME)
    credentials = StaticCredentialProvider(
        {reference: Credentials(SecretString("rzp_test_1234567890"), SecretString("sample-razorpay-secret"))}
    )
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(Config(base_url="http://127.0.0.1:12345/api"), credentials, http_client)
        connection = new_connection(provider, reference)
        flows: list[tuple[dex.Flow[Any], type[object], type[object], str]] = [
            (ListPaymentLinksFlow(connection), ListPaymentLinksInput, PaymentLinkPage, "listPaymentLinks"),
            (GetPaymentLinkFlow(connection), GetPaymentLinkInput, PaymentLinkSummary, "getPaymentLink"),
            (
                CreatePaymentLinkFlow(connection),
                CreatePaymentLinkInput,
                PaymentLinkSummary,
                "createPaymentLink",
            ),
            (
                CancelPaymentLinkFlow(connection),
                CancelPaymentLinkInput,
                PaymentLinkSummary,
                "cancelPaymentLink",
            ),
            (ListRefundsFlow(connection), ListRefundsInput, RefundPage, "listRefunds"),
            (GetRefundFlow(connection), GetRefundInput, RefundStatus, "getRefund"),
            (CreateNormalRefundFlow(connection), CreateNormalRefundInput, RefundStatus, "createNormalRefund"),
            (ListPaymentsFlow(connection), ListPaymentsInput, PaymentPage, "listPayments"),
            (CapturePaymentFlow(connection), CapturePaymentInput, PaymentStatus, "capturePayment"),
            (ListOrdersFlow(connection), ListOrdersInput, OrderPage, "listOrders"),
            (GetOrderFlow(connection), GetOrderInput, OrderSummary, "getOrder"),
            (CreateOrderFlow(connection), CreateOrderInput, OrderSummary, "createOrder"),
        ]
        registry = dex.Registry([flow for flow, _, _, _ in flows], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=server_address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=30)
            async with dex.AsyncClient(
                registry, cache, dex.ClientOptions(server_address=server_address)
            ) as dex_client:
                codecs = dex.CodecRegistry()
                for flow, input_type, output_type, operation in flows:
                    case = cases[operation]
                    payload = dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                    flow_input = codecs.resolve(input_type).decode(payload)
                    flow_id = f"razorpay-python-{operation}-{uuid4().hex}"
                    await dex_client.start_flow(flow, flow_id, flow_input)
                    result = await asyncio.wait_for(
                        dex_client.wait_for_flow(flow_id, timedelta(seconds=30)), 40
                    )
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    output = result.single_output(output_type)
                    encoded = codecs.resolve(output_type).encode(output)
                    expected = dict(case["expected"]["output"])
                    if operation == "createOrder":
                        expected["receipt"] = stable_keys["receipt"]
                    elif operation == "createPaymentLink":
                        expected["referenceId"] = stable_keys["reference_id"]
                    assert json.loads(encoded.data) == expected
            assert sorted(received) == sorted([*replies, *(("POST", path) for path in retry_targets)])
        finally:
            await worker.stop()
            await worker_task
            cache.close()
