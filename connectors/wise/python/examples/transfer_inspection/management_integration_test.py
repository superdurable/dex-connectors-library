# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex coverage for the Wise profile, balance, quote, and transfer Flows."""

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

from dex_connectors.wise import (
    BalancesOutput,
    BalanceSummary,
    CancelTransferInput,
    Client,
    Config,
    CreateBalanceInput,
    CreateQuoteInput,
    CreateTransferInput,
    Credentials,
    ExchangeRatesOutput,
    GetBalanceInput,
    GetExchangeRatesInput,
    GetProfileInput,
    GetQuoteInput,
    ListBalancesInput,
    ListPayinCurrenciesInput,
    ListProfilesInput,
    ListRecipientsInput,
    PayinCurrenciesOutput,
    ProfilesOutput,
    ProfileSummary,
    QuoteSummary,
    RecipientsOutput,
    TransferStatus,
    new_connection,
)

from .flow import CONNECTION_NAME
from .operations import (
    CancelTransferFlow,
    CreateBalanceFlow,
    CreateQuoteFlow,
    CreateTransferFlow,
    GetBalanceFlow,
    GetExchangeRatesFlow,
    GetProfileFlow,
    GetQuoteFlow,
    ListAvailableBalanceCurrenciesFlow,
    ListBalancesFlow,
    ListPayinCurrenciesFlow,
    ListProfilesFlow,
    ListRecipientsFlow,
)


@pytest.mark.asyncio
async def test_wise_management_flows(tmp_path: Path) -> None:
    """Run the Flows through Dex, including idempotent retries and cancellation confirmation."""
    fixture_path = Path(__file__).parents[5] / "conformance/connectors/wise/scenarios.json"
    scenarios = json.loads(fixture_path.read_text())["scenarios"]
    sample_names = {
        "listProfiles": "listProfiles-success",
        "getProfile": "getProfile-exact-provider-id",
        "getBalance": "getBalance-success",
        "createBalance": "createBalance-idempotentRetry",
        "listBalances": "listBalances-success",
        "listAvailableBalanceCurrencies": "listAvailableBalanceCurrencies-success",
        "listPayinCurrencies": "listPayinCurrencies-success",
        "listRecipients": "listRecipients-success",
        "getExchangeRates": "getExchangeRates-success",
        "createQuote": "createQuote-exact-amount-resend",
        "getQuote": "getQuote-success",
        "createTransfer": "createTransfer-idempotentRetry",
        "cancelTransfer": "cancelTransfer-conflict-confirmed",
    }
    cases = {case["operation"]: case for case in scenarios if case["name"] in sample_names.values()}
    pending: deque[dict[str, Any]] = deque()

    keys: dict[str, str] = {}

    def answer(request: httpx.Request) -> httpx.Response:
        exchange = pending.popleft()
        assert request.method == exchange["method"]
        assert request.url.path == exchange["path"]
        assert sorted(request.url.params.multi_items()) == sorted(
            (name, value) for name, values in exchange.get("query", {}).items() for value in values
        )
        payload = json.loads(request.content) if request.content else None
        expected = exchange.get("requestBody")
        if isinstance(expected, dict) and "customerTransactionId" in expected:
            assert isinstance(payload, dict)
            transaction = payload["customerTransactionId"]
            assert UUID(transaction).version == 5
            assert keys.setdefault(expected["customerTransactionId"], transaction) == transaction
            expected = {**expected, "customerTransactionId": transaction}
        assert payload == expected
        for header, values in exchange["requestHeaders"].items():
            actual = request.headers.get_list(header)
            if header.lower() == "x-idempotence-uuid":
                assert len(actual) == 1 and UUID(actual[0]).version == 5
                assert keys.setdefault(values[0], actual[0]) == actual[0]
            else:
                assert actual == values
        assert "Idempotency-Key" not in request.headers
        return httpx.Response(exchange["status"], headers=exchange["headers"], content=exchange["body"])

    server_address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    reference = ConnectionRef("wise", CONNECTION_NAME)
    credentials = StaticCredentialProvider({reference: Credentials(SecretString("sample-wise-api-token"))})
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(Config(base_url="http://127.0.0.1:12345"), credentials, http_client)
        connection = new_connection(provider, reference)
        flows: list[tuple[dex.Flow[Any], type[object], type[object], str]] = [
            (ListProfilesFlow(connection), ListProfilesInput, ProfilesOutput, "listProfiles"),
            (GetProfileFlow(connection), GetProfileInput, ProfileSummary, "getProfile"),
            (GetBalanceFlow(connection), GetBalanceInput, BalanceSummary, "getBalance"),
            (CreateBalanceFlow(connection), CreateBalanceInput, BalanceSummary, "createBalance"),
            (ListBalancesFlow(connection), ListBalancesInput, BalancesOutput, "listBalances"),
            (
                ListAvailableBalanceCurrenciesFlow(connection),
                ListPayinCurrenciesInput,
                PayinCurrenciesOutput,
                "listAvailableBalanceCurrencies",
            ),
            (
                ListPayinCurrenciesFlow(connection),
                ListPayinCurrenciesInput,
                PayinCurrenciesOutput,
                "listPayinCurrencies",
            ),
            (ListRecipientsFlow(connection), ListRecipientsInput, RecipientsOutput, "listRecipients"),
            (
                GetExchangeRatesFlow(connection),
                GetExchangeRatesInput,
                ExchangeRatesOutput,
                "getExchangeRates",
            ),
            (CreateQuoteFlow(connection), CreateQuoteInput, QuoteSummary, "createQuote"),
            (GetQuoteFlow(connection), GetQuoteInput, QuoteSummary, "getQuote"),
            (CreateTransferFlow(connection), CreateTransferInput, TransferStatus, "createTransfer"),
            (CancelTransferFlow(connection), CancelTransferInput, TransferStatus, "cancelTransfer"),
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
                    flow_id = f"wise-python-{operation}-{uuid4().hex}"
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
