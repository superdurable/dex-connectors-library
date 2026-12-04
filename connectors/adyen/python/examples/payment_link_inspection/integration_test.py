# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex Worker and Client verification for the Adyen Python Flow."""

import asyncio
import json
import os
from datetime import timedelta
from pathlib import Path
from typing import Any
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.adyen import (
    CardBrands,
    Client,
    Config,
    CreatedPaymentLink,
    CreatePaymentLinkInput,
    Credentials,
    ExpirePaymentLinkInput,
    GetPaymentLinkInput,
    ListPaymentMethodsInput,
    LookupCardBrandsByBINInput,
    PaymentLinkStatus,
    PaymentMethodPage,
    PaymentModificationInput,
    PaymentModificationReceipt,
    PaymentReferenceModificationInput,
    new_connection,
)

from .flow import CONNECTION_NAME, PaymentLinkInspectionFlow


@pytest.mark.asyncio
async def test_payment_link_inspection_retries_503(tmp_path: Path) -> None:
    """Run the checked-in Flow across real Dex retry and persistence boundaries."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        assert request.url.path == "/v72/paymentLinks/PL50C5F751CED39G71"
        assert request.headers["X-API-Key"] == "sample-adyen-api-key"
        if len(requests) == 1:
            return httpx.Response(503)
        return httpx.Response(
            200,
            json={
                "id": "PL50C5F751CED39G71",
                "status": "completed",
                "amount": {"currency": "EUR"},
            },
        )

    reference = ConnectionRef("adyen", CONNECTION_NAME)
    credentials = Credentials(SecretString("sample-adyen-api-key"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345/v72"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flow = PaymentLinkInspectionFlow(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"adyen-python-{uuid4().hex}"
                await client.start_flow(
                    flow, flow_id, GetPaymentLinkInput(payment_link_id="PL50C5F751CED39G71")
                )
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert result.single_output(PaymentLinkStatus).id == "PL50C5F751CED39G71"
                assert result.single_output(PaymentLinkStatus).status == "completed"
                assert len(requests) == 2
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()


@pytest.mark.asyncio
async def test_adyen_resource_flows(tmp_path: Path) -> None:
    """Replay provider requests from a Dex Worker, including a create retry."""
    from .operations import (
        CancelPaymentFlow,
        CapturePaymentFlow,
        CreatePaymentLinkFlow,
        ExpirePaymentLinkFlow,
        ListPaymentMethodsFlow,
        LookupCardBrandsByBINFlow,
        RefundPaymentFlow,
        ReversePaymentFlow,
        UpdateAuthorisedAmountFlow,
    )

    fixture_path = Path(__file__).parents[5] / "conformance/connectors/adyen/scenarios.json"
    scenarios = json.loads(fixture_path.read_text())["scenarios"]
    sample_names = {
        "lookupCardBrandsByBIN": "lookupCardBrandsByBIN-success",
        "capturePayment": "capturePayment-success",
        "cancelPayment": "cancelPayment-success",
        "refundPayment": "refundPayment-success",
        "reversePayment": "reversePayment-success",
        "updateAuthorisedAmount": "updateAuthorisedAmount-success",
        "listPaymentMethods": "listPaymentMethods-listed",
        "createPaymentLink": "createPaymentLink-exactMinorUnits",
        "expirePaymentLink": "expirePaymentLink-expired",
    }
    cases = {case["operation"]: case for case in scenarios if case["name"] in sample_names.values()}
    replies = {}
    create_target = ("POST", "/paymentLinks")
    received: list[tuple[str, str]] = []
    create_keys: list[str] = []
    for case in cases.values():
        exchange = case["exchanges"][0]
        replies[exchange["method"], exchange["path"]] = exchange

    def answer(request: httpx.Request) -> httpx.Response:
        target = (request.method, request.url.path.removeprefix("/v72"))
        exchange = replies[target]
        for header, values in exchange["requestHeaders"].items():
            assert request.headers.get_list(header) == values
        assert sorted(request.url.params.multi_items()) == sorted(
            (name, value) for name, values in exchange.get("query", {}).items() for value in values
        )
        payload = json.loads(request.content) if request.content else None
        assert payload == exchange.get("requestBody")
        idempotency_key = request.headers.get("Idempotency-Key")
        if exchange["keyMode"] == "derived":
            assert idempotency_key and len(idempotency_key) <= 64
        else:
            assert not idempotency_key
        if target == create_target and idempotency_key:
            create_keys.append(idempotency_key)
        received.append(target)
        if target == create_target and received.count(target) == 1:
            return httpx.Response(503)
        return httpx.Response(exchange["status"], headers=exchange["headers"], content=exchange["body"])

    server_address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    reference = ConnectionRef("adyen", CONNECTION_NAME)
    credentials = StaticCredentialProvider({reference: Credentials(SecretString("sample-adyen-api-key"))})
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(Config(base_url="http://127.0.0.1:12345/v72"), credentials, http_client)
        connection = new_connection(provider, reference)
        flows: list[tuple[dex.Flow[Any], type[object], type[object], str]] = [
            (
                LookupCardBrandsByBINFlow(connection),
                LookupCardBrandsByBINInput,
                CardBrands,
                "lookupCardBrandsByBIN",
            ),
            (
                CapturePaymentFlow(connection),
                PaymentModificationInput,
                PaymentModificationReceipt,
                "capturePayment",
            ),
            (
                CancelPaymentFlow(connection),
                PaymentReferenceModificationInput,
                PaymentModificationReceipt,
                "cancelPayment",
            ),
            (
                RefundPaymentFlow(connection),
                PaymentModificationInput,
                PaymentModificationReceipt,
                "refundPayment",
            ),
            (
                ReversePaymentFlow(connection),
                PaymentReferenceModificationInput,
                PaymentModificationReceipt,
                "reversePayment",
            ),
            (
                UpdateAuthorisedAmountFlow(connection),
                PaymentModificationInput,
                PaymentModificationReceipt,
                "updateAuthorisedAmount",
            ),
            (
                ListPaymentMethodsFlow(connection),
                ListPaymentMethodsInput,
                PaymentMethodPage,
                "listPaymentMethods",
            ),
            (
                CreatePaymentLinkFlow(connection),
                CreatePaymentLinkInput,
                CreatedPaymentLink,
                "createPaymentLink",
            ),
            (
                ExpirePaymentLinkFlow(connection),
                ExpirePaymentLinkInput,
                PaymentLinkStatus,
                "expirePaymentLink",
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
            ) as dex_client:
                codecs = dex.CodecRegistry()
                for flow, input_type, output_type, operation in flows:
                    case = cases[operation]
                    payload = dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                    flow_input = codecs.resolve(input_type).decode(payload)
                    flow_id = f"adyen-python-{operation}-{uuid4().hex}"
                    await dex_client.start_flow(flow, flow_id, flow_input)
                    result = await asyncio.wait_for(
                        dex_client.wait_for_flow(flow_id, timedelta(seconds=30)), 40
                    )
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    output = result.single_output(output_type)
                    encoded = codecs.resolve(output_type).encode(output)
                    assert json.loads(encoded.data) == case["expected"]["output"]
            assert len(create_keys) == 2 and create_keys[0] == create_keys[1]
            assert sorted(received) == sorted([*replies, create_target])
        finally:
            await worker.stop()
            await worker_task
            cache.close()
