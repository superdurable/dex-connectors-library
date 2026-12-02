# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex coverage for the Shopify resource and tracking Flows."""

import asyncio
import hashlib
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

from dex_connectors.shopify import (
    Client,
    Config,
    CountOrdersInput,
    CreateOrderInput,
    CreateProductInput,
    Credentials,
    DeletedOrder,
    DeletedProduct,
    DeleteOrderInput,
    DeleteProductInput,
    GetProductInput,
    ListOrdersInput,
    ListProductsInput,
    Order,
    OrderCount,
    OrderPage,
    Product,
    ProductPage,
    UpdateOrderInput,
    UpdateProductInput,
    new_connection,
)

from .flow import CONNECTION_NAME
from .operations import (
    CountOrdersFlow,
    CreateOrderFlow,
    CreateProductFlow,
    DeleteOrderFlow,
    DeleteProductFlow,
    GetProductFlow,
    ListOrdersFlow,
    ListProductsFlow,
    UpdateOrderFlow,
    UpdateProductFlow,
)


@pytest.mark.asyncio
async def test_shopify_resource_flows(tmp_path: Path) -> None:
    """Replay provider requests from a Dex Worker, including a creation retry."""
    fixture_path = Path(__file__).parents[5] / "conformance/connectors/shopify/scenarios.json"
    scenarios = json.loads(fixture_path.read_text())["scenarios"]
    sample_names = {
        "listOrders": "listOrders-cursor",
        "countOrders": "countOrders-success",
        "createOrder": "createOrder-success",
        "updateOrder": "updateOrder-success",
        "deleteOrder": "deleteOrder-success",
        "getProduct": "getProduct-exact-id",
        "listProducts": "listProducts-cursor",
        "createProduct": "createProduct-success",
        "updateProduct": "updateProduct-success",
        "deleteProduct": "deleteProduct-success",
    }
    cases = {case["operation"]: case for case in scenarios if case["name"] in sample_names.values()}
    replies = {}
    retry_targets = {("POST", "/orders.json")}
    order_markers: list[str] = []
    received: list[tuple[str, str]] = []
    for case in cases.values():
        exchange = case["exchanges"][0]
        replies[exchange["method"], exchange["path"]] = exchange

    def answer(request: httpx.Request) -> httpx.Response:
        target = (request.method, request.url.path.removeprefix("/admin/api/2026-10"))
        exchange = replies[target]
        for header, values in exchange["requestHeaders"].items():
            assert request.headers.get_list(header) == values
        assert sorted(request.url.params.multi_items()) == sorted(
            (name, value) for name, values in exchange.get("query", {}).items() for value in values
        )
        payload = json.loads(request.content) if request.content else None
        expected_payload = exchange.get("requestBody")
        if target == ("POST", "/orders.json"):
            assert isinstance(expected_payload, dict) and isinstance(payload, dict)
            marker = payload["order"]["note_attributes"][0]
            assert marker["name"] == "dex_call_id"
            assert marker["value"]
            if order_markers:
                assert marker["value"] == order_markers[0]
            order_markers.append(marker["value"])
            marker["value"] = expected_payload["order"]["note_attributes"][0]["value"]
        if target == ("POST", "/products.json"):
            assert isinstance(expected_payload, dict) and isinstance(payload, dict)
            product = payload["product"]
            call_id = product["tags"].split("dex_call_id:")[-1]
            assert call_id
            assert product["handle"] == "dex-" + hashlib.sha256(call_id.encode()).hexdigest()
            product["handle"] = expected_payload["product"]["handle"]
            product["tags"] = expected_payload["product"]["tags"]
        assert payload == expected_payload
        assert "Idempotency-Key" not in request.headers
        received.append(target)
        if target in retry_targets and received.count(target) == 1:
            return httpx.Response(503)
        return httpx.Response(exchange["status"], headers=exchange["headers"], content=exchange["body"])

    server_address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    reference = ConnectionRef("shopify", CONNECTION_NAME)
    credentials = StaticCredentialProvider({reference: Credentials(SecretString("test-token"))})
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(Config(shop_subdomain="test-shop"), credentials, http_client)
        connection = new_connection(provider, reference)
        flows: list[tuple[dex.Flow[Any], type[object], type[object], str]] = [
            (ListOrdersFlow(connection), ListOrdersInput, OrderPage, "listOrders"),
            (CountOrdersFlow(connection), CountOrdersInput, OrderCount, "countOrders"),
            (CreateOrderFlow(connection), CreateOrderInput, Order, "createOrder"),
            (UpdateOrderFlow(connection), UpdateOrderInput, Order, "updateOrder"),
            (DeleteOrderFlow(connection), DeleteOrderInput, DeletedOrder, "deleteOrder"),
            (GetProductFlow(connection), GetProductInput, Product, "getProduct"),
            (ListProductsFlow(connection), ListProductsInput, ProductPage, "listProducts"),
            (CreateProductFlow(connection), CreateProductInput, Product, "createProduct"),
            (UpdateProductFlow(connection), UpdateProductInput, Product, "updateProduct"),
            (DeleteProductFlow(connection), DeleteProductInput, DeletedProduct, "deleteProduct"),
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
                    flow_id = f"shopify-python-{operation}-{uuid4().hex}"
                    await dex_client.start_flow(flow, flow_id, flow_input)
                    result = await asyncio.wait_for(
                        dex_client.wait_for_flow(flow_id, timedelta(seconds=30)), 40
                    )
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    output = result.single_output(output_type)
                    encoded = codecs.resolve(output_type).encode(output)
                    assert isinstance(encoded.data, (str, bytes))
                    assert json.loads(encoded.data) == case["expected"]["output"]
            assert sorted(received) == sorted([*replies, *retry_targets])
        finally:
            await worker.stop()
            await worker_task
            cache.close()
