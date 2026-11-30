# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Replay the Go-recorded ActiveCampaign provider scenarios."""

import json
import sys
from copy import deepcopy
from pathlib import Path

import dex_connectors.sdk as sdk
import pytest

import dex_connectors.activecampaign as activecampaign

ROOT = Path(__file__).parents[4]
sys.path.insert(0, str(ROOT / "conformance/runners/python"))
import connector_scenarios as conformance  # noqa: E402

SCENARIOS = [
    scenario
    for scenario in conformance.load_scenarios(ROOT / "conformance/connectors/activecampaign/scenarios.json")
    if scenario["operation"]
    in {
        "listContacts",
        "getContact",
        "listAccounts",
        "getAccount",
        "listTags",
        "getTag",
        "listLists",
        "getList",
        "listDealNotes",
        "getDealNote",
        "updateAccount",
        "updateAccountContact",
        "updateConnection",
        "updateContact",
        "syncContact",
        "updateDeal",
        "updateDealNote",
        "updateEcommerceCustomer",
        "updateTag",
        "createAccount",
        "createAccountContact",
        "createConnection",
        "createDeal",
        "createDealNote",
        "createEcommerceCustomer",
        "createTag",
        "applyTagToContact",
        "removeTagFromContact",
        "subscribeContactToList",
        "unsubscribeContactFromList",
        "deleteAccount",
        "deleteAccountContact",
        "deleteConnection",
        "deleteDeal",
        "deleteEcommerceCustomer",
        "deleteTag",
        "listDeals",
        "getDeal",
        "listEcommerceCustomers",
        "getEcommerceCustomer",
        "listEcommerceOrders",
        "getEcommerceOrder",
        "listEcommerceOrderProducts",
        "getEcommerceOrderProduct",
        "listProductsForEcommerceOrder",
        "listAccountContacts",
        "getAccountContact",
        "listContactListMemberships",
        "listContactTags",
        "listConnections",
        "getConnection",
    }
]
CONNECTION = sdk.ConnectionRef("activecampaign", "activecampaign")
ADAPTER = conformance.PythonOperationAdapter(
    "activecampaign",
    CONNECTION,
    activecampaign,
    lambda http_client, recorder: activecampaign.Client(
        activecampaign.Config(base_url="http://127.0.0.1:8848/api/3"),
        conformance.static_credentials(
            CONNECTION,
            activecampaign.Credentials(
                sdk.SecretString(
                    "" if recorder.scenario["name"].endswith("-credentialLostAfterUnknown") else "test-token"
                )
            ),
        ),
        http_client,
    ),
    with_context=True,
    input_types={
        "subscribeContactToList": activecampaign.SetContactListMembershipInput,
        "unsubscribeContactFromList": activecampaign.SetContactListMembershipInput,
    },
)


@pytest.mark.parametrize("scenario", SCENARIOS, ids=lambda scenario: scenario["name"])
async def test_connector_conformance(scenario: dict[str, object]) -> None:
    """Compare Python requests, outputs, and decisions with Go recordings."""
    await conformance.replay(scenario, ADAPTER.invoke, path_prefix="/api/3")


@pytest.mark.parametrize("total_minor", [-(1 << 63), (1 << 63) - 1])
async def test_order_total_preserves_signed_int64(total_minor: int) -> None:
    """Retain the exact minor units through the provider and Dex output codec."""
    scenario = deepcopy(next(s for s in SCENARIOS if s["name"] == "getEcommerceOrder-success"))
    exchange = scenario["exchanges"][0]
    body = json.loads(exchange["body"])
    body["ecomOrder"]["totalPrice"] = str(total_minor)
    exchange["body"] = json.dumps(body)
    scenario["expected"]["output"]["totalMinor"] = total_minor
    await conformance.replay(scenario, ADAPTER.invoke, path_prefix="/api/3")
