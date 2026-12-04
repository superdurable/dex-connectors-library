# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Run SES identity, template, and email operations through a real Dex Worker."""

import asyncio
import json
import os
from collections import deque
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.amazon_ses import (
    Client,
    Config,
    CreateCustomVerificationEmailTemplateInput,
    CreatedEmailIdentity,
    CreateEmailIdentityInput,
    CreateEmailTemplateInput,
    Credentials,
    CustomVerificationEmailTemplate,
    CustomVerificationEmailTemplatePage,
    DeleteCustomVerificationEmailTemplateInput,
    DeletedEmailIdentity,
    DeletedEmailTemplate,
    DeleteEmailIdentityInput,
    DeleteEmailTemplateInput,
    EmailIdentityPage,
    EmailTemplate,
    EmailTemplatePage,
    GetCustomVerificationEmailTemplateInput,
    GetEmailTemplateInput,
    ListCustomVerificationEmailTemplatesInput,
    ListEmailIdentitiesInput,
    ListEmailTemplatesInput,
    SendCustomVerificationEmailInput,
    SendEmailInput,
    SendTemplatedEmailInput,
    SentEmail,
    UpdateCustomVerificationEmailTemplateInput,
    UpdateEmailTemplateInput,
    new_connection,
)

from .flow import CONNECTION_NAME
from .operations import (
    CreateCustomVerificationEmailTemplateFlow,
    CreateEmailIdentityFlow,
    CreateEmailTemplateFlow,
    DeleteCustomVerificationEmailTemplateFlow,
    DeleteEmailIdentityFlow,
    DeleteEmailTemplateFlow,
    GetCustomVerificationEmailTemplateFlow,
    GetEmailTemplateFlow,
    ListCustomVerificationEmailTemplatesFlow,
    ListEmailIdentitiesFlow,
    ListEmailTemplatesFlow,
    SendCustomVerificationEmailFlow,
    SendEmailFlow,
    SendTemplatedEmailFlow,
    UpdateCustomVerificationEmailTemplateFlow,
    UpdateEmailTemplateFlow,
)


@pytest.mark.asyncio
async def test_ses_management_flows(tmp_path: Path) -> None:
    """Verify a recovered 503 and the email send cap through Dex."""
    fixture_path = Path(__file__).parents[6] / "conformance/connectors/amazon/ses/scenarios.json"
    scenarios = {case["name"]: case for case in json.loads(fixture_path.read_text())["scenarios"]}
    pending: deque[dict[str, Any]] = deque()

    def answer(request: httpx.Request) -> httpx.Response:
        exchange = pending.popleft()
        assert request.method == exchange["method"]
        assert request.url.path == exchange["path"]
        assert sorted(request.url.params.multi_items()) == sorted(
            (name, value) for name, values in exchange.get("query", {}).items() for value in values
        )
        assert (json.loads(request.content) if request.content else None) == exchange.get("requestBody")
        for name, values in exchange["requestHeaders"].items():
            assert request.headers.get_list(name) == values
        return httpx.Response(
            exchange["status"], headers=exchange["headers"], content=exchange["body"].encode()
        )

    server_address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    reference = ConnectionRef("amazon-ses", CONNECTION_NAME)
    credentials = Credentials(
        SecretString("AKIASESCONNECTOR"), SecretString("ses-test-secret"), SecretString("")
    )
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(endpoint="http://127.0.0.1:12345", region="eu-west-1"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
            lambda: datetime(2026, 10, 30, tzinfo=UTC),
        )
        connection = new_connection(provider, reference)
        flows: list[tuple[dex.Flow[Any], type[object], type[object], str]] = [
            (
                CreateEmailIdentityFlow(connection),
                CreateEmailIdentityInput,
                CreatedEmailIdentity,
                "createIdentity-created",
            ),
            (ListEmailIdentitiesFlow(connection), ListEmailIdentitiesInput, EmailIdentityPage, "list-page"),
            (
                DeleteEmailIdentityFlow(connection),
                DeleteEmailIdentityInput,
                DeletedEmailIdentity,
                "delete-deleted",
            ),
            (SendEmailFlow(connection), SendEmailInput, SentEmail, "send-503-then-acknowledged"),
            (
                CreateEmailTemplateFlow(connection),
                CreateEmailTemplateInput,
                EmailTemplate,
                "template-create-created",
            ),
            (GetEmailTemplateFlow(connection), GetEmailTemplateInput, EmailTemplate, "template-get-found"),
            (
                ListEmailTemplatesFlow(connection),
                ListEmailTemplatesInput,
                EmailTemplatePage,
                "template-list-opaque-query",
            ),
            (
                UpdateEmailTemplateFlow(connection),
                UpdateEmailTemplateInput,
                EmailTemplate,
                "template-update-updated",
            ),
            (
                DeleteEmailTemplateFlow(connection),
                DeleteEmailTemplateInput,
                DeletedEmailTemplate,
                "template-delete-deleted",
            ),
            (SendTemplatedEmailFlow(connection), SendTemplatedEmailInput, SentEmail, "template-send-sent"),
            (
                CreateCustomVerificationEmailTemplateFlow(connection),
                CreateCustomVerificationEmailTemplateInput,
                CustomVerificationEmailTemplate,
                "custom-create-created",
            ),
            (
                GetCustomVerificationEmailTemplateFlow(connection),
                GetCustomVerificationEmailTemplateInput,
                CustomVerificationEmailTemplate,
                "custom-get-found",
            ),
            (
                ListCustomVerificationEmailTemplatesFlow(connection),
                ListCustomVerificationEmailTemplatesInput,
                CustomVerificationEmailTemplatePage,
                "custom-list-page",
            ),
            (
                UpdateCustomVerificationEmailTemplateFlow(connection),
                UpdateCustomVerificationEmailTemplateInput,
                CustomVerificationEmailTemplate,
                "custom-update-updated",
            ),
            (
                DeleteCustomVerificationEmailTemplateFlow(connection),
                DeleteCustomVerificationEmailTemplateInput,
                DeletedEmailTemplate,
                "custom-delete-deleted",
            ),
            (
                SendCustomVerificationEmailFlow(connection),
                SendCustomVerificationEmailInput,
                SentEmail,
                "custom-send-sent",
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
            ) as client:
                codecs = dex.CodecRegistry()
                for flow, input_type, output_type, name in flows:
                    case = scenarios[name]
                    pending.extend(case["exchanges"])
                    payload = dex.Value(dex.WireKind.JSON, json.dumps(case["input"]))
                    flow_input = codecs.resolve(input_type).decode(payload)
                    flow_id = f"ses-python-{name}-{uuid4().hex}"
                    await client.start_flow(flow, flow_id, flow_input)
                    result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=30)), 40)
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    encoded = codecs.resolve(output_type).encode(result.single_output(output_type))
                    assert isinstance(encoded.data, (str, bytes))
                    assert json.loads(encoded.data) == case["expected"]["output"]
                    assert not pending
                send_flow = next(flow for flow, _, _, name in flows if name == "send-503-then-acknowledged")
                ambiguous = scenarios["send-ambiguous-three-dispatches"]
                pending.extend(ambiguous["exchanges"])
                send_input = codecs.resolve(SendEmailInput).decode(
                    dex.Value(dex.WireKind.JSON, json.dumps(ambiguous["input"]))
                )
                flow_id = f"ses-send-cap-{uuid4().hex}"
                await client.start_flow(send_flow, flow_id, send_input)
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=30)), 40)
                assert result.status == dex.FlowStatus.FAILED
                assert result.error_message and "uncertain" in result.error_message.lower()
                assert not pending
        finally:
            await worker.stop()
            await worker_task
            cache.close()
