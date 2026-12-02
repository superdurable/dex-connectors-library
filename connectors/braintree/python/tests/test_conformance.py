# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Replay the Go-recorded Braintree provider scenarios."""

import sys
from pathlib import Path

import dex_connectors.sdk as sdk
import pytest

import dex_connectors.braintree as braintree

ROOT = Path(__file__).parents[4]
sys.path.insert(0, str(ROOT / "conformance/runners/python"))
import connector_scenarios as conformance  # type: ignore[import-not-found]  # noqa: E402

OPERATIONS = {
    "getTransaction",
    "getDispute",
    "searchDisputes",
    "searchTransactions",
    "getCustomer",
    "getPaymentMethod",
    "getRefund",
    "deleteDisputeEvidence",
    "chargePaymentMethod",
    "captureTransaction",
    "voidTransaction",
    "refundTransaction",
    "deletePaymentMethodFromVault",
    "updateCustomer",
    "deleteCustomer",
}
SCENARIOS = [
    case
    for case in conformance.load_scenarios(ROOT / "conformance/connectors/braintree/scenarios.json")
    if case["operation"] in OPERATIONS
]
CONNECTION = sdk.ConnectionRef("braintree", "braintree")
TEST_CREDENTIALS = braintree.Credentials("sample-public-key", sdk.SecretString("sample-private-key"))
ADAPTER = conformance.PythonOperationAdapter(
    "braintree",
    CONNECTION,
    braintree,
    lambda http_client, _recorder: braintree.Client(
        braintree.Config(base_url="http://127.0.0.1:8848"),
        conformance.static_credentials(CONNECTION, TEST_CREDENTIALS),
        http_client,
    ),
    with_context=True,
    input_types={
        "voidTransaction": braintree.GetTransactionInput,
        "deletePaymentMethodFromVault": braintree.GetPaymentMethodInput,
        "deleteCustomer": braintree.GetCustomerInput,
    },
)


@pytest.mark.parametrize("scenario", SCENARIOS, ids=lambda scenario: scenario["name"])
async def test_connector_conformance(scenario: dict[str, object]) -> None:
    """Compare Python requests, outputs, and decisions with Go recordings."""
    await conformance.replay(scenario, ADAPTER.invoke, path_prefix="")
