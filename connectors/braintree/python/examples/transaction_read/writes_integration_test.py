# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Run Braintree writes through a real Dex Worker."""

import asyncio
import json
import os
import sys
from base64 import b64decode, b64encode
from copy import deepcopy
from datetime import timedelta
from email import policy
from email.parser import BytesParser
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
    CreateCustomerInput,
    CreateDisputeFileEvidenceInput,
    CreateDisputeTextEvidenceInput,
    Credentials,
    CustomerDeleteResult,
    CustomerProfile,
    DeleteDisputeEvidenceInput,
    DisputeEvidenceDeleteResult,
    DisputeEvidenceProfile,
    DisputeProfile,
    DisputeTextEvidenceProfile,
    GetCustomerInput,
    GetDisputeInput,
    GetPaymentMethodInput,
    GetTransactionInput,
    PaymentMethodDeleteResult,
    PaymentMethodProfile,
    RefundProfile,
    RefundTransactionInput,
    TransactionProfile,
    UpdateCreditCardBillingAddressInput,
    UpdateCreditCardCardholderNameInput,
    UpdateCreditCardExpirationDateInput,
    UpdateCustomerInput,
    VaultPaymentMethodInput,
    new_connection,
)

from . import limited_flows, write_flows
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
            recorder = _recorder_with_flow_call_id(active_scenario, request)
        response: httpx.Response = await recorder.answer(request)
        return response

    server_address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    reference = ConnectionRef("braintree", CONNECTION_NAME)
    credentials = Credentials("sample-public-key", SecretString("sample-private-key"))
    (tmp_path / "sample.pdf").write_bytes(b"%PDF-1.4\n1 0 obj\n<<>>\nendobj\n%%EOF\n")
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:8848", evidence_directory=str(tmp_path)),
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
        accept_dispute = limited_flows.AcceptDisputeFlow(connection)
        create_dispute_text_evidence = limited_flows.CreateDisputeTextEvidenceFlow(connection)
        create_dispute_file_evidence = limited_flows.CreateDisputeFileEvidenceFlow(connection)
        finalize_dispute = limited_flows.FinalizeDisputeFlow(connection)
        vault_payment_method = limited_flows.VaultPaymentMethodFlow(connection)
        update_credit_card_cardholder_name = limited_flows.UpdateCreditCardCardholderNameFlow(connection)
        update_credit_card_expiration_date = limited_flows.UpdateCreditCardExpirationDateFlow(connection)
        update_credit_card_billing_address = limited_flows.UpdateCreditCardBillingAddressFlow(connection)
        create_customer = limited_flows.CreateCustomerFlow(connection)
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
            (accept_dispute, GetDisputeInput, DisputeProfile, "acceptDispute-success"),
            (
                create_dispute_text_evidence,
                CreateDisputeTextEvidenceInput,
                DisputeTextEvidenceProfile,
                "createDisputeTextEvidence-success",
            ),
            (
                create_dispute_file_evidence,
                CreateDisputeFileEvidenceInput,
                DisputeEvidenceProfile,
                "createDisputeFileEvidence-success",
            ),
            (finalize_dispute, GetDisputeInput, DisputeProfile, "finalizeDispute-success"),
            (
                vault_payment_method,
                VaultPaymentMethodInput,
                PaymentMethodProfile,
                "vaultPaymentMethod-success",
            ),
            (
                update_credit_card_cardholder_name,
                UpdateCreditCardCardholderNameInput,
                PaymentMethodProfile,
                "updateCreditCardCardholderName-success",
            ),
            (
                update_credit_card_expiration_date,
                UpdateCreditCardExpirationDateInput,
                PaymentMethodProfile,
                "updateCreditCardExpirationDate-success",
            ),
            (
                update_credit_card_billing_address,
                UpdateCreditCardBillingAddressInput,
                PaymentMethodProfile,
                "updateCreditCardBillingAddress-success",
            ),
            (create_customer, CreateCustomerInput, CustomerProfile, "createCustomer-success"),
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
                (accept_dispute, GetDisputeInput, DisputeProfile, "acceptDispute-unknownThenConfirmed"),
                (
                    create_customer,
                    CreateCustomerInput,
                    CustomerProfile,
                    "createCustomer-unavailableThenSuccess",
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


def _recorder_with_flow_call_id(scenario: dict[str, Any], request: httpx.Request) -> Any:
    body = request.content
    content_type = request.headers["content-type"]
    if content_type.startswith("multipart/"):
        message = BytesParser(policy=policy.default).parsebytes(
            f"Content-Type: {content_type}\r\n\r\n".encode() + body
        )
        operations = next(
            part
            for part in message.iter_parts()
            if part.get_param("name", header="content-disposition") == "operations"
        )
        payload = operations.get_payload(decode=True)
        assert isinstance(payload, bytes)
        body = payload
    identity = json.loads(body)["variables"]["input"]["clientMutationId"]
    assert UUID(identity).version == 5
    fixture = deepcopy(scenario)
    for exchange in fixture["exchanges"]:
        request_body = exchange["requestBody"]
        if "$multipart" in request_body:
            part = request_body["$multipart"][0]
            operations_json = json.loads(b64decode(part["bodyBase64"]))
            _replace_provider_call_id(operations_json["variables"]["input"], identity)
            part["bodyBase64"] = b64encode(
                json.dumps(operations_json, separators=(",", ":"), sort_keys=True).encode()
            ).decode()
        elif "input" in request_body["variables"]:
            _replace_provider_call_id(request_body["variables"]["input"], identity)
    return ExchangeRecorder(fixture, identity, "")


def _replace_provider_call_id(fields: dict[str, object], identity: str) -> None:
    fields["clientMutationId"] = identity
    if "apiRequestKey" in fields:
        fields["apiRequestKey"] = identity
