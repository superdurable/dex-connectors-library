# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex coverage for the NetSuite customer and vendor Flows."""

import asyncio
import json
import os
from collections import deque
from datetime import timedelta
from pathlib import Path
from typing import Any
from uuid import UUID, uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.oracle_netsuite import (
    Client,
    Config,
    CreateCustomerInput,
    CreateVendorInput,
    Credentials,
    CustomerList,
    CustomerSummary,
    GetCustomerInput,
    GetVendorInput,
    ListCustomersInput,
    ListVendorsInput,
    UpdateCustomerInput,
    UpdateVendorInput,
    VendorList,
    VendorSummary,
    new_connection,
)

from .flow import CONNECTION_NAME
from .operations import (
    CreateCustomerFlow,
    CreateVendorFlow,
    DeleteCustomerFlow,
    DeleteVendorFlow,
    GetVendorFlow,
    ListCustomersFlow,
    ListVendorsFlow,
    UpdateCustomerFlow,
    UpdateVendorFlow,
)


@pytest.mark.asyncio
async def test_netsuite_record_flows(tmp_path: Path) -> None:
    """Run the Flows through Dex, including create retries that confirm an existing record."""
    fixture_path = Path(__file__).parents[6] / "conformance/connectors/oracle/netsuite/scenarios.json"
    scenarios = json.loads(fixture_path.read_text())["scenarios"]
    sample_names = {
        "listCustomers": "listCustomers-exact-integer-pagination",
        "createCustomer": "createCustomer-read-back",
        "updateCustomer": "updateCustomer-updated",
        "deleteCustomer": "deleteCustomer-deleted",
        "listVendors": "listVendors-listed",
        "getVendor": "getVendor-found",
        "createVendor": "createVendor-read-back",
        "updateVendor": "updateVendor-updated",
        "deleteVendor": "deleteVendor-deleted",
    }
    cases = {case["operation"]: case for case in scenarios if case["name"] in sample_names.values()}
    pending: deque[dict[str, Any]] = deque()

    external_ids: dict[str, str] = {}

    def answer(request: httpx.Request) -> httpx.Response:
        exchange = pending.popleft()
        assert request.method == exchange["method"]
        expected_path = exchange["path"]
        for recorded, actual in external_ids.items():
            expected_path = expected_path.replace(recorded, actual)
        assert request.url.path == expected_path
        assert sorted(request.url.params.multi_items()) == sorted(
            (name, value) for name, values in exchange.get("query", {}).items() for value in values
        )
        payload = json.loads(request.content) if request.content else None
        expected_payload = exchange.get("requestBody")
        if isinstance(expected_payload, dict) and "externalId" in expected_payload:
            assert isinstance(payload, dict)
            recorded, actual = expected_payload["externalId"], payload["externalId"]
            assert actual.startswith("dex-") and UUID(actual[4:]).version == 5
            assert external_ids.setdefault(recorded, actual) == actual
            expected_payload = {**expected_payload, "externalId": actual}
        assert payload == expected_payload
        for header, values in exchange["requestHeaders"].items():
            assert request.headers.get_list(header) == values
        assert "Idempotency-Key" not in request.headers
        return httpx.Response(exchange["status"], headers=exchange["headers"], content=exchange["body"])

    server_address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    reference = ConnectionRef("oracle-netsuite", CONNECTION_NAME)
    credentials = StaticCredentialProvider(
        {
            reference: Credentials(
                "synthetic-client-id",
                SecretString("synthetic-client-secret"),
                SecretString("test-oracle-netsuite-token"),
                SecretString("synthetic-refresh-token"),
            )
        }
    )
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(
                base_url="http://127.0.0.1:12345",
                authorization_endpoint="http://127.0.0.1:12345/authorize",
                token_endpoint="http://127.0.0.1:12345/token",
            ),
            credentials,
            http_client,
        )
        connection = new_connection(provider, reference)
        flows: list[tuple[dex.Flow[Any], type[object], type[object], str]] = [
            (ListCustomersFlow(connection), ListCustomersInput, CustomerList, "listCustomers"),
            (CreateCustomerFlow(connection), CreateCustomerInput, CustomerSummary, "createCustomer"),
            (UpdateCustomerFlow(connection), UpdateCustomerInput, CustomerSummary, "updateCustomer"),
            (DeleteCustomerFlow(connection), GetCustomerInput, CustomerSummary, "deleteCustomer"),
            (ListVendorsFlow(connection), ListVendorsInput, VendorList, "listVendors"),
            (GetVendorFlow(connection), GetVendorInput, VendorSummary, "getVendor"),
            (CreateVendorFlow(connection), CreateVendorInput, VendorSummary, "createVendor"),
            (UpdateVendorFlow(connection), UpdateVendorInput, VendorSummary, "updateVendor"),
            (DeleteVendorFlow(connection), GetVendorInput, VendorSummary, "deleteVendor"),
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
                    pending.extend(case["exchanges"])
                    payload = dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                    flow_input = codecs.resolve(input_type).decode(payload)
                    flow_id = f"oracle-netsuite-python-{operation}-{uuid4().hex}"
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
