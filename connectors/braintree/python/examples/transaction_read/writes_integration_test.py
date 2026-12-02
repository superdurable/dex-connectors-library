# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Run Braintree writes through a real Dex Worker."""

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

from dex_connectors.braintree import (
    CaptureTransactionInput,
    ChargePaymentMethodInput,
    Client,
    Config,
    Credentials,
    CustomerDeleteResult,
    CustomerProfile,
    DeleteDisputeEvidenceInput,
    DisputeEvidenceDeleteResult,
    GetCustomerInput,
    GetPaymentMethodInput,
    GetTransactionInput,
    PaymentMethodDeleteResult,
    RefundProfile,
    RefundTransactionInput,
    TransactionProfile,
    UpdateCustomerInput,
    new_connection,
)

from . import write_flows
from .flow import CONNECTION_NAME

ROOT = Path(__file__).parents[5]
sys.path.insert(0, str(ROOT / "conformance/runners/python"))
from connector_scenarios import ExchangeRecorder, load_scenarios  # type: ignore[import-not-found]  # noqa: E402


@pytest.mark.asyncio
async def test_braintree_write_flows(tmp_path: Path) -> None:
    """Verify write outcomes and stable provider keys through a real Dex Worker."""
    scenarios = {
        case["name"]: case
        for case in load_scenarios(ROOT / "conformance/connectors/braintree/scenarios.json")
    }
    recorder: Any = None
    active_scenario: dict[str, Any]

    async def answer(request: httpx.Request) -> httpx.Response:
        nonlocal recorder
        if recorder is None:
            recorder = _recorder_with_flow_call_id(active_scenario, request.content)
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
        delete_dispute_evidence = write_flows.DeleteDisputeEvidenceFlow(connection)
        charge_payment_method = write_flows.ChargePaymentMethodFlow(connection)
        capture_transaction = write_flows.CaptureTransactionFlow(connection)
        void_transaction = write_flows.VoidTransactionFlow(connection)
        refund_transaction = write_flows.RefundTransactionFlow(connection)
        delete_payment_method_from_vault = write_flows.DeletePaymentMethodFromVaultFlow(connection)
        update_customer = write_flows.UpdateCustomerFlow(connection)
        delete_customer = write_flows.DeleteCustomerFlow(connection)
        flows: list[tuple[dex.Flow[Any], type[object], type[object], str]] = [
            (
                delete_dispute_evidence,
                DeleteDisputeEvidenceInput,
                DisputeEvidenceDeleteResult,
                "deleteDisputeEvidence-success",
            ),
            (
                charge_payment_method,
                ChargePaymentMethodInput,
                TransactionProfile,
                "chargePaymentMethod-success",
            ),
            (capture_transaction, CaptureTransactionInput, TransactionProfile, "captureTransaction-success"),
            (void_transaction, GetTransactionInput, TransactionProfile, "voidTransaction-success"),
            (refund_transaction, RefundTransactionInput, RefundProfile, "refundTransaction-success"),
            (
                delete_payment_method_from_vault,
                GetPaymentMethodInput,
                PaymentMethodDeleteResult,
                "deletePaymentMethodFromVault-success",
            ),
            (update_customer, UpdateCustomerInput, CustomerProfile, "updateCustomer-success"),
            (delete_customer, GetCustomerInput, CustomerDeleteResult, "deleteCustomer-success"),
        ]
        registry = dex.Registry([flow for flow, _, _, _ in flows], allow_async_handlers=True)
        flows.extend(
            (
                (
                    charge_payment_method,
                    ChargePaymentMethodInput,
                    TransactionProfile,
                    "chargePaymentMethod-serverFailureThenSuccess",
                ),
                (
                    capture_transaction,
                    CaptureTransactionInput,
                    TransactionProfile,
                    "captureTransaction-serverFailureThenSuccess",
                ),
                (
                    void_transaction,
                    GetTransactionInput,
                    TransactionProfile,
                    "voidTransaction-serverFailureThenSuccess",
                ),
                (
                    refund_transaction,
                    RefundTransactionInput,
                    RefundProfile,
                    "refundTransaction-serverFailureThenSuccess",
                ),
                (
                    capture_transaction,
                    CaptureTransactionInput,
                    TransactionProfile,
                    "captureTransaction-full-amount",
                ),
                (refund_transaction, RefundTransactionInput, RefundProfile, "refundTransaction-full-amount"),
                (
                    update_customer,
                    UpdateCustomerInput,
                    CustomerProfile,
                    "updateCustomer-clears-contact-fields",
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
                    active_scenario = case
                    recorder = None
                    payload = dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                    flow_input = codecs.resolve(input_type).decode(payload)
                    flow_id = f"braintree-python-{name}-{uuid4().hex}"
                    await client.start_flow(flow, flow_id, flow_input)
                    result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=30)), 40)
                    assert recorder is not None, "Braintree Flow sent no request"
                    recorder.assert_complete()
                    assert result.status == dex.FlowStatus.COMPLETED, f"{name}: {result.error_message}"
                    encoded = codecs.resolve(output_type).encode(result.single_output(output_type))
                    assert isinstance(encoded.data, (str, bytes))
                    assert json.loads(encoded.data) == case["expected"]["output"]
        finally:
            await worker.stop()
            await worker_task
            cache.close()


def _recorder_with_flow_call_id(scenario: dict[str, Any], body: bytes) -> Any:
    identity = json.loads(body)["variables"]["input"]["clientMutationId"]
    assert UUID(identity).version == 5
    fixture = deepcopy(scenario)
    for exchange in fixture["exchanges"]:
        fields = exchange["requestBody"]["variables"]["input"]
        fields["clientMutationId"] = identity
        if "apiRequestKey" in fields:
            fields["apiRequestKey"] = identity
    return ExchangeRecorder(fixture, identity, "")
