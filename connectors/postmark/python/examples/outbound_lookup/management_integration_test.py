# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex coverage for the Postmark email, template, bounce, suppression, and inbound activity Flows."""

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

from dex_connectors.postmark import (
    ActivateBounceInput,
    Bounce,
    BouncePage,
    Client,
    Config,
    CreateSuppressionInput,
    CreateTemplateInput,
    Credentials,
    DeletedTemplate,
    DeleteSuppressionInput,
    DeleteTemplateInput,
    GetBounceInput,
    GetInboundMessageDetailsInput,
    GetTemplateInput,
    InboundMessage,
    InboundMessageAction,
    InboundMessageActionInput,
    InboundMessagePage,
    ListBouncesInput,
    ListInboundMessagesInput,
    ListSuppressionsInput,
    ListTemplatesInput,
    MessagePage,
    SendEmailInput,
    SendEmailWithTemplateInput,
    SentEmail,
    SuppressionAction,
    SuppressionPage,
    Template,
    TemplatePage,
    UpdateTemplateInput,
    new_connection,
)

from .flow import CONNECTION_NAME, OutboundLookupFlow, OutboundLookupRequest
from .operations import (
    ActivateBounceFlow,
    BypassInboundMessageFlow,
    CreateSuppressionFlow,
    CreateTemplateFlow,
    DeleteSuppressionFlow,
    DeleteTemplateFlow,
    GetBounceFlow,
    GetInboundMessageDetailsFlow,
    GetTemplateFlow,
    ListBouncesFlow,
    ListInboundMessagesFlow,
    ListSuppressionsFlow,
    ListTemplatesFlow,
    RetryInboundMessageFlow,
    SendEmailFlow,
    SendEmailWithTemplateFlow,
    UpdateTemplateFlow,
)


@pytest.mark.asyncio
async def test_postmark_management_flows(tmp_path: Path) -> None:
    """Run the Flows through Dex, including confirmation before repeating ambiguous writes."""
    fixture_path = Path(__file__).parents[5] / "conformance/connectors/postmark/scenarios.json"
    scenarios = json.loads(fixture_path.read_text())["scenarios"]
    sample_names = {
        "listOutboundMessages": "listOutboundMessages-success",
        "sendEmail": "sendEmail-confirm-after-unknown",
        "listTemplates": "listTemplates-success",
        "getTemplate": "getTemplate-success",
        "createTemplate": "createTemplate-confirm-after-unknown",
        "updateTemplate": "updateTemplate-success",
        "deleteTemplate": "deleteTemplate-success",
        "listBounces": "listBounces-success",
        "getBounce": "getBounce-exact-provider-id",
        "activateBounce": "activateBounce-success",
        "listSuppressions": "listSuppressions-success",
        "createSuppression": "createSuppression-success",
        "deleteSuppression": "deleteSuppression-success",
        "sendEmailWithTemplate": "sendEmailWithTemplate-confirm-after-unknown",
        "listInboundMessages": "listInboundMessages-success",
        "getInboundMessageDetails": "getInboundMessageDetails-success",
        "bypassInboundMessage": "bypassInboundMessage-confirm-after-unknown",
        "retryInboundMessage": "retryInboundMessage-confirm-after-unknown",
    }
    cases = {case["operation"]: case for case in scenarios if case["name"] in sample_names.values()}
    pending: deque[dict[str, Any]] = deque()

    markers: dict[str, str] = {}

    def apply_markers(text: str) -> str:
        for recorded, observed in markers.items():
            text = text.replace(recorded, observed)
        return text

    def answer(request: httpx.Request) -> httpx.Response:
        exchange = pending.popleft()
        assert request.method == exchange["method"]
        payload = json.loads(request.content) if request.content else None
        expected = exchange.get("requestBody")
        if isinstance(expected, dict) and "Metadata" in expected:
            assert isinstance(payload, dict)
            recorded = expected["Metadata"]["dex_call_id"]
            marker = payload["Metadata"]["dex_call_id"]
            assert UUID(marker).version == 5
            assert markers.setdefault(recorded, marker) == marker
        if (
            isinstance(expected, dict)
            and isinstance(expected.get("Alias"), str)
            and expected["Alias"].startswith("dex-")
        ):
            assert isinstance(payload, dict)
            alias = payload["Alias"]
            assert alias.startswith("dex-") and UUID(alias.removeprefix("dex-")).version == 5
            assert markers.setdefault(expected["Alias"], alias) == alias
        assert request.url.path == apply_markers(exchange["path"])
        assert sorted(request.url.params.multi_items()) == sorted(
            (name, apply_markers(value))
            for name, values in exchange.get("query", {}).items()
            for value in values
        )
        assert payload == json.loads(apply_markers(json.dumps(expected)))
        for header, values in exchange["requestHeaders"].items():
            assert request.headers.get_list(header) == values
        assert "Idempotency-Key" not in request.headers
        return httpx.Response(
            exchange["status"], headers=exchange["headers"], content=apply_markers(exchange["body"])
        )

    server_address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    reference = ConnectionRef("postmark", CONNECTION_NAME)
    credentials = StaticCredentialProvider({reference: Credentials(SecretString("test-secret-token"))})
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(Config(base_url="http://127.0.0.1:12345"), credentials, http_client)
        connection = new_connection(provider, reference)
        flows: list[tuple[dex.Flow[Any], type[object], type[object], str]] = [
            (OutboundLookupFlow(connection), OutboundLookupRequest, MessagePage, "listOutboundMessages"),
            (SendEmailFlow(connection), SendEmailInput, SentEmail, "sendEmail"),
            (ListTemplatesFlow(connection), ListTemplatesInput, TemplatePage, "listTemplates"),
            (GetTemplateFlow(connection), GetTemplateInput, Template, "getTemplate"),
            (CreateTemplateFlow(connection), CreateTemplateInput, Template, "createTemplate"),
            (UpdateTemplateFlow(connection), UpdateTemplateInput, Template, "updateTemplate"),
            (DeleteTemplateFlow(connection), DeleteTemplateInput, DeletedTemplate, "deleteTemplate"),
            (ListBouncesFlow(connection), ListBouncesInput, BouncePage, "listBounces"),
            (GetBounceFlow(connection), GetBounceInput, Bounce, "getBounce"),
            (ActivateBounceFlow(connection), ActivateBounceInput, Bounce, "activateBounce"),
            (ListSuppressionsFlow(connection), ListSuppressionsInput, SuppressionPage, "listSuppressions"),
            (
                CreateSuppressionFlow(connection),
                CreateSuppressionInput,
                SuppressionAction,
                "createSuppression",
            ),
            (
                DeleteSuppressionFlow(connection),
                DeleteSuppressionInput,
                SuppressionAction,
                "deleteSuppression",
            ),
            (
                SendEmailWithTemplateFlow(connection),
                SendEmailWithTemplateInput,
                SentEmail,
                "sendEmailWithTemplate",
            ),
            (
                ListInboundMessagesFlow(connection),
                ListInboundMessagesInput,
                InboundMessagePage,
                "listInboundMessages",
            ),
            (
                GetInboundMessageDetailsFlow(connection),
                GetInboundMessageDetailsInput,
                InboundMessage,
                "getInboundMessageDetails",
            ),
            (
                BypassInboundMessageFlow(connection),
                InboundMessageActionInput,
                InboundMessageAction,
                "bypassInboundMessage",
            ),
            (
                RetryInboundMessageFlow(connection),
                InboundMessageActionInput,
                InboundMessageAction,
                "retryInboundMessage",
            ),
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
                    flow_id = f"postmark-python-{operation}-{uuid4().hex}"
                    await dex_client.start_flow(flow, flow_id, flow_input)
                    result = await asyncio.wait_for(
                        dex_client.wait_for_flow(flow_id, timedelta(seconds=30)), 40
                    )
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    output = result.single_output(output_type)
                    encoded = codecs.resolve(output_type).encode(output)
                    assert isinstance(encoded.data, (str, bytes))
                    assert json.loads(encoded.data) == json.loads(
                        apply_markers(json.dumps(case["expected"]["output"]))
                    )
                    assert not pending
        finally:
            await worker.stop()
            await worker_task
            cache.close()
