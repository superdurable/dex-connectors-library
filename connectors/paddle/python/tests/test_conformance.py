# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Replay the Go-recorded Paddle provider scenarios."""

import sys
from pathlib import Path

import dex_connectors.sdk as sdk
import pytest

import dex_connectors.paddle as paddle

ROOT = Path(__file__).parents[4]
sys.path.insert(0, str(ROOT / "conformance/runners/python"))
import connector_scenarios as conformance  # type: ignore[import-not-found]  # noqa: E402

OPERATIONS = {
    "updateCustomer",
    "archiveCustomer",
    "updateDiscount",
    "archiveDiscount",
    "updateProduct",
    "archiveProduct",
    "updatePrice",
    "archivePrice",
    "updateTransaction",
    "cancelTransaction",
    "setNextBillingDate",

    "getCustomer",
    "getDiscount",
    "getPrice",
    "getProduct",
    "getSubscription",
    "getTransaction",
    "listCustomers",
    "listDiscounts",
    "listPrices",
    "listProducts",
    "listSubscriptions",
    "listTransactions",
}
SCENARIOS = [
    scenario
    for scenario in conformance.load_scenarios(ROOT / "conformance/connectors/paddle/scenarios.json")
    if scenario["operation"] in OPERATIONS
]
CONNECTION = sdk.ConnectionRef("paddle", "paddle")
TEST_CREDENTIALS = paddle.Credentials(sdk.SecretString("sample-paddle-api-key"))
ADAPTER = conformance.PythonOperationAdapter(
    "paddle",
    CONNECTION,
    paddle,
    lambda http_client, _recorder: paddle.Client(
        paddle.Config(base_url="http://127.0.0.1:8848/api"),
        conformance.static_credentials(CONNECTION, TEST_CREDENTIALS),
        http_client,
    ),
    input_types={
        "archiveCustomer": paddle.CustomerIDInput,
        "archiveDiscount": paddle.DiscountIDInput,
        "archiveProduct": paddle.ProductIDInput,
        "archivePrice": paddle.PriceIDInput,
        "cancelTransaction": paddle.GetTransactionInput,

        "getCustomer": paddle.CustomerIDInput,
        "getDiscount": paddle.DiscountIDInput,
        "getProduct": paddle.ProductIDInput,
        "getPrice": paddle.PriceIDInput,
        "getSubscription": paddle.SubscriptionIDInput,
    },
)


@pytest.mark.parametrize("scenario", SCENARIOS, ids=lambda scenario: scenario["name"])
async def test_connector_conformance(scenario: dict[str, object]) -> None:
    """Compare Python requests, outputs, and decisions with Go recordings."""
    await conformance.replay(scenario, ADAPTER.invoke, path_prefix="/api")
