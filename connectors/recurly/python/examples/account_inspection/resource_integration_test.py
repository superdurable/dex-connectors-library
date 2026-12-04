# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex coverage for the Recurly resource and tracking Flows."""

import asyncio
import json
import os
import re
from collections import deque
from datetime import timedelta
from pathlib import Path
from typing import Any
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.recurly import (
    AccountIdentity,
    AccountLifecycle,
    AccountPage,
    AccountTimeZone,
    CancelSubscriptionInput,
    Client,
    Config,
    CreateAccountInput,
    CreatePlanInput,
    Credentials,
    DeletedPlan,
    DeletePlanInput,
    GetInvoiceInput,
    GetPlanInput,
    GetSubscriptionInput,
    InvoicePage,
    InvoiceSummary,
    ListAccountsInput,
    ListInvoicesInput,
    ListPlansInput,
    ListSubscriptionsInput,
    PlanPage,
    PlanSummary,
    ReactivateAccountInput,
    ReactivateSubscriptionInput,
    RenamePlanInput,
    SetAccountTimeZoneInput,
    SubscriptionPage,
    SubscriptionSummary,
    new_connection,
)

from .flow import CONNECTION_NAME
from .operations import (
    CancelSubscriptionFlow,
    CreateAccountFlow,
    CreatePlanFlow,
    DeletePlanFlow,
    GetInvoiceFlow,
    GetPlanFlow,
    GetSubscriptionFlow,
    ListAccountsFlow,
    ListInvoicesFlow,
    ListPlansFlow,
    ListSubscriptionsFlow,
    ReactivateAccountFlow,
    ReactivateSubscriptionFlow,
    RenamePlanFlow,
    SetAccountTimeZoneFlow,
)


@pytest.mark.asyncio
async def test_recurly_resource_flows(tmp_path: Path) -> None:
    """Run the Flows through Dex, including safe retries and confirmation by code."""
    fixture_path = Path(__file__).parents[5] / "conformance/connectors/recurly/scenarios.json"
    scenarios = json.loads(fixture_path.read_text())["scenarios"]
    sample_names = {
        "listInvoices": "listInvoices-success",
        "getInvoice": "getInvoice-success",
        "listPlans": "listPlans-success",
        "getPlan": "getPlan-success",
        "createPlan": "createPlan-duplicateCode",
        "renamePlan": "renamePlan-success",
        "deletePlan": "deletePlan-alreadyDeleted",
        "listSubscriptions": "listSubscriptions-success",
        "getSubscription": "getSubscription-success",
        "cancelSubscription": "cancelSubscription-already",
        "reactivateSubscription": "reactivateSubscription-already",
        "listAccounts": "listAccounts-success",
        "setAccountTimeZone": "setAccountTimeZone-success",
        "reactivateAccount": "reactivateAccount-alreadyActive",
        "createAccount": "createAccount-duplicateCode",
    }
    cases = {case["operation"]: case for case in scenarios if case["name"] in sample_names.values()}
    pending: deque[dict[str, Any]] = deque()
    codes: dict[str, str] = {}

    def answer(request: httpx.Request) -> httpx.Response:
        exchange = pending.popleft()
        request_body = json.loads(request.content) if request.content else None
        expected_body = exchange.get("requestBody")
        if isinstance(expected_body, dict) and "code" in expected_body:
            assert isinstance(request_body, dict)
            recorded_code, actual_code = expected_body["code"], request_body["code"]
            prefix = recorded_code.rsplit("_", 1)[0]
            assert re.fullmatch(re.escape(prefix) + r"_[0-9a-f]{32}", actual_code)
            assert codes.setdefault(recorded_code, actual_code) == actual_code
            expected_body = {**expected_body, "code": actual_code}
        assert request_body == expected_body
        assert request.method == exchange["method"]
        assert request.url.path == substitute_codes("/api" + exchange["path"], codes)
        assert sorted(request.url.params.multi_items()) == sorted(
            (name, value) for name, values in exchange.get("query", {}).items() for value in values
        )
        for header, values in exchange["requestHeaders"].items():
            assert request.headers.get_list(header) == values
        assert "Idempotency-Key" not in request.headers
        return httpx.Response(
            exchange["status"], headers=exchange["headers"], content=substitute_codes(exchange["body"], codes)
        )

    server_address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    reference = ConnectionRef("recurly", CONNECTION_NAME)
    credentials = StaticCredentialProvider({reference: Credentials(SecretString("sample-recurly-api-key"))})
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(Config(base_url="http://127.0.0.1:12345/api"), credentials, http_client)
        connection = new_connection(provider, reference)
        flows: list[tuple[dex.Flow[Any], type[object], type[object], str]] = [
            (ListInvoicesFlow(connection), ListInvoicesInput, InvoicePage, "listInvoices"),
            (GetInvoiceFlow(connection), GetInvoiceInput, InvoiceSummary, "getInvoice"),
            (ListPlansFlow(connection), ListPlansInput, PlanPage, "listPlans"),
            (GetPlanFlow(connection), GetPlanInput, PlanSummary, "getPlan"),
            (CreatePlanFlow(connection), CreatePlanInput, PlanSummary, "createPlan"),
            (RenamePlanFlow(connection), RenamePlanInput, PlanSummary, "renamePlan"),
            (DeletePlanFlow(connection), DeletePlanInput, DeletedPlan, "deletePlan"),
            (
                ListSubscriptionsFlow(connection),
                ListSubscriptionsInput,
                SubscriptionPage,
                "listSubscriptions",
            ),
            (GetSubscriptionFlow(connection), GetSubscriptionInput, SubscriptionSummary, "getSubscription"),
            (
                CancelSubscriptionFlow(connection),
                CancelSubscriptionInput,
                SubscriptionSummary,
                "cancelSubscription",
            ),
            (
                ReactivateSubscriptionFlow(connection),
                ReactivateSubscriptionInput,
                SubscriptionSummary,
                "reactivateSubscription",
            ),
            (ListAccountsFlow(connection), ListAccountsInput, AccountPage, "listAccounts"),
            (
                SetAccountTimeZoneFlow(connection),
                SetAccountTimeZoneInput,
                AccountTimeZone,
                "setAccountTimeZone",
            ),
            (
                ReactivateAccountFlow(connection),
                ReactivateAccountInput,
                AccountLifecycle,
                "reactivateAccount",
            ),
            (CreateAccountFlow(connection), CreateAccountInput, AccountIdentity, "createAccount"),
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
                    if operation == "createPlan":
                        pending.append({**case["exchanges"][0], "status": 500, "headers": {}, "body": ""})
                    pending.extend(case["exchanges"])
                    payload = dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                    flow_input = codecs.resolve(input_type).decode(payload)
                    flow_id = f"recurly-python-{operation}-{uuid4().hex}"
                    await dex_client.start_flow(flow, flow_id, flow_input)
                    result = await asyncio.wait_for(
                        dex_client.wait_for_flow(flow_id, timedelta(seconds=30)), 40
                    )
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    output = result.single_output(output_type)
                    encoded = codecs.resolve(output_type).encode(output)
                    assert isinstance(encoded.data, (str, bytes))
                    expected = case["expected"]["output"].copy()
                    if expected.get("code") in codes:
                        expected["code"] = codes[expected["code"]]
                    assert json.loads(encoded.data) == expected
                    assert not pending
        finally:
            await worker.stop()
            await worker_task
            cache.close()


def substitute_codes(text: str, codes: dict[str, str]) -> str:
    for recorded, actual in codes.items():
        text = text.replace(recorded, actual)
    return text
