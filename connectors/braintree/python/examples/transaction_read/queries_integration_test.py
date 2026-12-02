# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Run Braintree reads through a real Dex Worker."""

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

from dex_connectors.braintree import (
    Client,
    Config,
    Credentials,
    CustomerProfile,
    DisputeProfile,
    DisputesPage,
    GetCustomerInput,
    GetDisputeInput,
    GetPaymentMethodInput,
    GetRefundInput,
    PaymentMethodProfile,
    RefundProfile,
    SearchDisputesInput,
    SearchTransactionsInput,
    TransactionsPage,
    new_connection,
)

from . import operations
from .flow import CONNECTION_NAME

ROOT = Path(__file__).parents[5]
sys.path.insert(0, str(ROOT / "conformance/runners/python"))
from connector_scenarios import ExchangeRecorder, load_scenarios  # type: ignore[import-not-found]  # noqa: E402


@pytest.mark.asyncio
async def test_braintree_query_flows(tmp_path: Path) -> None:
    """Verify every added read through a real Dex Worker."""
    scenarios = {
        case["name"]: case
        for case in load_scenarios(ROOT / "conformance/connectors/braintree/scenarios.json")
    }
    recorder: Any = None

    async def answer(request: httpx.Request) -> httpx.Response:
        response: httpx.Response = await recorder.answer(request)
        return response

    server_address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    reference = ConnectionRef("braintree", CONNECTION_NAME)
    credentials = Credentials("sample-public-key", SecretString("sample-private-key"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:8848"),
            StaticCredentialProvider({reference: credentials}),
            http_client=http_client,
        )
        connection = new_connection(provider, reference)
        get_dispute = operations.GetDisputeFlow(connection)
        search_transactions = operations.SearchTransactionsFlow(connection)
        flows: list[tuple[dex.Flow[Any], type[object], type[object], str]] = [
            (get_dispute, GetDisputeInput, DisputeProfile, "getDispute-success"),
            (
                operations.SearchDisputesFlow(connection),
                SearchDisputesInput,
                DisputesPage,
                "searchDisputes-success",
            ),
            (search_transactions, SearchTransactionsInput, TransactionsPage, "searchTransactions-success"),
            (operations.GetCustomerFlow(connection), GetCustomerInput, CustomerProfile, "getCustomer-found"),
            (
                operations.GetPaymentMethodFlow(connection),
                GetPaymentMethodInput,
                PaymentMethodProfile,
                "getPaymentMethod-found",
            ),
            (operations.GetRefundFlow(connection), GetRefundInput, RefundProfile, "getRefund-found"),
        ]
        registry = dex.Registry([flow for flow, _, _, _ in flows], allow_async_handlers=True)
        flows.extend(
            (
                (get_dispute, GetDisputeInput, DisputeProfile, "getDispute-omits-empty-evidence"),
                (
                    search_transactions,
                    SearchTransactionsInput,
                    TransactionsPage,
                    "searchTransactions-empty-last-page",
                ),
            )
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
                    recorder = ExchangeRecorder(case, case["callId"], "")
                    payload = dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                    flow_input = codecs.resolve(input_type).decode(payload)
                    flow_id = f"braintree-python-{name}-{uuid4().hex}"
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
