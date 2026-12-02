# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex coverage for the WooCommerce resource and tracking Flows."""

import asyncio
import json
import os
from collections import deque
from datetime import timedelta
from pathlib import Path
from typing import Any
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.woocommerce import (
    Client,
    Config,
    CreateCustomerInput,
    CreateOrderInput,
    CreateProductInput,
    Credentials,
    Customer,
    CustomerPage,
    DeleteCustomerInput,
    DeleteOrderInput,
    DeleteProductInput,
    GetCustomerInput,
    GetOrderInput,
    GetProductInput,
    ListCustomersInput,
    ListProductsInput,
    Order,
    Product,
    ProductPage,
    UpdateCustomerInput,
    UpdateOrderInput,
    UpdateProductInput,
    new_connection,
)

from .flow import CONNECTION_NAME
from .operations import (
    CreateCustomerFlow,
    CreateOrderFlow,
    CreateProductFlow,
    DeleteCustomerFlow,
    DeleteOrderFlow,
    DeleteProductFlow,
    GetCustomerFlow,
    GetOrderFlow,
    GetProductFlow,
    ListCustomersFlow,
    ListProductsFlow,
    UpdateCustomerFlow,
    UpdateOrderFlow,
    UpdateProductFlow,
)


@pytest.mark.asyncio
async def test_woocommerce_resource_flows(tmp_path: Path) -> None:
    """Replay provider requests from a Dex Worker, including a creation retry."""
    fixture_path = Path(__file__).parents[5] / "conformance/connectors/woocommerce/scenarios.json"
    scenarios = json.loads(fixture_path.read_text())["scenarios"]
    sample_names = {
        "getOrder": "getOrder-success",
        "createOrder": "createOrder-exact-ids",
        "updateOrder": "updateOrder-success",
        "listCustomers": "listCustomers-success",
        "getCustomer": "getCustomer-success",
        "createCustomer": "createCustomer-success",
        "updateCustomer": "updateCustomer-success",
        "deleteCustomer": "deleteCustomer-success",
        "listProducts": "listProducts-success",
        "getProduct": "getProduct-exact-id",
        "createProduct": "createProduct-success",
        "updateProduct": "updateProduct-success",
        "deleteProduct": "deleteProduct-success",
        "deleteOrder": "deleteOrder-success",
    }
    cases = {case["operation"]: case for case in scenarios if case["name"] in sample_names.values()}
    pending: deque[dict[str, Any]] = deque()

    def answer(request: httpx.Request) -> httpx.Response:
        exchange = pending.popleft()
        assert request.method == exchange["method"]
        assert request.url.path == exchange["path"]
        assert sorted(request.url.params.multi_items()) == sorted(
            (name, value) for name, values in exchange.get("query", {}).items() for value in values
        )
        payload = json.loads(request.content) if request.content else None
        assert payload == exchange.get("requestBody")
        for header, values in exchange["requestHeaders"].items():
            assert request.headers.get_list(header) == values
        assert "Idempotency-Key" not in request.headers
        return httpx.Response(exchange["status"], headers=exchange["headers"], content=exchange["body"])

    server_address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    reference = ConnectionRef("woocommerce", CONNECTION_NAME)
    credentials = StaticCredentialProvider(
        {
            reference: Credentials(
                consumer_key=SecretString("ck_test"), consumer_secret=SecretString("cs_test")
            )
        }
    )
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(Config(store_url="http://127.0.0.1:12345"), credentials, http_client)
        connection = new_connection(provider, reference)
        flows: list[tuple[dex.Flow[Any], type[object], type[object], str]] = [
            (GetOrderFlow(connection), GetOrderInput, Order, "getOrder"),
            (CreateOrderFlow(connection), CreateOrderInput, Order, "createOrder"),
            (UpdateOrderFlow(connection), UpdateOrderInput, Order, "updateOrder"),
            (ListCustomersFlow(connection), ListCustomersInput, CustomerPage, "listCustomers"),
            (GetCustomerFlow(connection), GetCustomerInput, Customer, "getCustomer"),
            (CreateCustomerFlow(connection), CreateCustomerInput, Customer, "createCustomer"),
            (UpdateCustomerFlow(connection), UpdateCustomerInput, Customer, "updateCustomer"),
            (DeleteCustomerFlow(connection), DeleteCustomerInput, Customer, "deleteCustomer"),
            (ListProductsFlow(connection), ListProductsInput, ProductPage, "listProducts"),
            (GetProductFlow(connection), GetProductInput, Product, "getProduct"),
            (CreateProductFlow(connection), CreateProductInput, Product, "createProduct"),
            (UpdateProductFlow(connection), UpdateProductInput, Product, "updateProduct"),
            (DeleteProductFlow(connection), DeleteProductInput, Product, "deleteProduct"),
            (DeleteOrderFlow(connection), DeleteOrderInput, Order, "deleteOrder"),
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
                    if operation == "createOrder":
                        pending.append({**case["exchanges"][0], "status": 500, "headers": {}, "body": ""})
                    pending.extend(case["exchanges"])
                    payload = dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                    flow_input = codecs.resolve(input_type).decode(payload)
                    flow_id = f"woocommerce-python-{operation}-{uuid4().hex}"
                    await dex_client.start_flow(flow, flow_id, flow_input)
                    result = await asyncio.wait_for(
                        dex_client.wait_for_flow(flow_id, timedelta(seconds=30)), 40
                    )
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    output = result.single_output(output_type)
                    encoded = codecs.resolve(output_type).encode(output)
                    assert isinstance(encoded.data, (str, bytes))
                    assert json.loads(encoded.data) == case["expected"]["output"]
                    assert not pending
        finally:
            await worker.stop()
            await worker_task
            cache.close()
