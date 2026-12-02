# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex coverage for the Kit subscriber and resource Flows."""

import asyncio
import json
import os
from collections import deque
from datetime import timedelta
from pathlib import Path
from typing import Any
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.kit import (
    AddSubscriberToFormInput,
    AddSubscriberToSequenceInput,
    Client,
    Config,
    CreateCustomFieldInput,
    CreateTagInput,
    Credentials,
    CustomFieldDeletion,
    CustomFieldIDInput,
    CustomFieldMetadata,
    CustomFieldsPage,
    FormsPage,
    GetSubscriberInput,
    ListCustomFieldsInput,
    ListFormsInput,
    ListFormSubscribersInput,
    ListSequencesInput,
    ListSequenceSubscribersInput,
    ListTagsInput,
    ListTagSubscribersInput,
    SequencesPage,
    SubscriberMetadata,
    SubscribersPage,
    TagMetadata,
    TagRemoval,
    TagsPage,
    TagSubscriberInput,
    UpdateCustomFieldInput,
    UpsertSubscriberInput,
    new_connection,
)

from .flow import CONNECTION_NAME
from .operations import (
    AddSubscriberToFormFlow,
    AddSubscriberToSequenceFlow,
    CreateCustomFieldFlow,
    CreateTagFlow,
    DeleteCustomFieldFlow,
    GetSubscriberFlow,
    ListCustomFieldsFlow,
    ListFormsFlow,
    ListFormSubscribersFlow,
    ListSequencesFlow,
    ListSequenceSubscribersFlow,
    ListTagsFlow,
    ListTagSubscribersFlow,
    RemoveTagFromSubscriberFlow,
    TagSubscriberFlow,
    UpdateCustomFieldFlow,
    UpsertSubscriberFlow,
)


@pytest.mark.asyncio
async def test_kit_management_flows(tmp_path: Path) -> None:
    """Run the Flows through Dex, including sequence enrollment retries and large subscriber IDs."""
    fixture_path = Path(__file__).parents[5] / "conformance/connectors/kit/scenarios.json"
    scenarios = json.loads(fixture_path.read_text())["scenarios"]
    sample_names = {
        "getSubscriber": "getSubscriber-maximum-signed-identifier",
        "upsertSubscriber": "upsertSubscriber-success",
        "listTags": "listTags-success",
        "createTag": "createTag-success",
        "tagSubscriber": "tagSubscriber-success",
        "removeTagFromSubscriber": "removeTagFromSubscriber-success",
        "listCustomFields": "listCustomFields-success",
        "createCustomField": "createCustomField-success",
        "updateCustomField": "updateCustomField-success",
        "deleteCustomField": "deleteCustomField-success",
        "listForms": "listForms-success",
        "listFormSubscribers": "listFormSubscribers-success",
        "addSubscriberToForm": "addSubscriberToForm-success",
        "listSequences": "listSequences-success",
        "listSequenceSubscribers": "listSequenceSubscribers-success",
        "addSubscriberToSequence": "addSubscriberToSequence-retry-503-then-enrolled",
        "listTagSubscribers": "listTagSubscribers-success",
    }
    uncertain = next(case for case in scenarios if case["name"] == "addSubscriberToSequence-uncertain")
    cases = {case["operation"]: case for case in scenarios if case["name"] in sample_names.values()}
    pending: deque[dict[str, Any]] = deque()

    def answer(request: httpx.Request) -> httpx.Response:
        exchange = pending.popleft()
        assert request.method == exchange["method"]
        assert request.url.path == "/v4" + exchange["path"]
        assert sorted(request.url.params.multi_items()) == sorted(
            (name, value) for name, values in exchange.get("query", {}).items() for value in values
        )
        payload = json.loads(request.content) if request.content else None
        assert payload == exchange.get("requestBody")
        for header, values in exchange["requestHeaders"].items():
            assert request.headers.get_list(header) == values
        assert "Idempotency-Key" not in request.headers
        return httpx.Response(exchange["status"], headers=exchange["headers"], content=exchange["body"])

    server_address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    reference = ConnectionRef("kit", CONNECTION_NAME)
    credentials = StaticCredentialProvider({reference: Credentials(SecretString("test-token"))})
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(Config(base_url="http://127.0.0.1:12345/v4"), credentials, http_client)
        connection = new_connection(provider, reference)
        flows: list[tuple[dex.Flow[Any], type[object], type[object], str]] = [
            (GetSubscriberFlow(connection), GetSubscriberInput, SubscriberMetadata, "getSubscriber"),
            (UpsertSubscriberFlow(connection), UpsertSubscriberInput, SubscriberMetadata, "upsertSubscriber"),
            (ListTagsFlow(connection), ListTagsInput, TagsPage, "listTags"),
            (CreateTagFlow(connection), CreateTagInput, TagMetadata, "createTag"),
            (TagSubscriberFlow(connection), TagSubscriberInput, SubscriberMetadata, "tagSubscriber"),
            (
                RemoveTagFromSubscriberFlow(connection),
                TagSubscriberInput,
                TagRemoval,
                "removeTagFromSubscriber",
            ),
            (ListCustomFieldsFlow(connection), ListCustomFieldsInput, CustomFieldsPage, "listCustomFields"),
            (
                CreateCustomFieldFlow(connection),
                CreateCustomFieldInput,
                CustomFieldMetadata,
                "createCustomField",
            ),
            (
                UpdateCustomFieldFlow(connection),
                UpdateCustomFieldInput,
                CustomFieldMetadata,
                "updateCustomField",
            ),
            (DeleteCustomFieldFlow(connection), CustomFieldIDInput, CustomFieldDeletion, "deleteCustomField"),
            (ListFormsFlow(connection), ListFormsInput, FormsPage, "listForms"),
            (
                ListFormSubscribersFlow(connection),
                ListFormSubscribersInput,
                SubscribersPage,
                "listFormSubscribers",
            ),
            (
                AddSubscriberToFormFlow(connection),
                AddSubscriberToFormInput,
                SubscriberMetadata,
                "addSubscriberToForm",
            ),
            (ListSequencesFlow(connection), ListSequencesInput, SequencesPage, "listSequences"),
            (
                ListSequenceSubscribersFlow(connection),
                ListSequenceSubscribersInput,
                SubscribersPage,
                "listSequenceSubscribers",
            ),
            (
                AddSubscriberToSequenceFlow(connection),
                AddSubscriberToSequenceInput,
                SubscriberMetadata,
                "addSubscriberToSequence",
            ),
            (
                ListTagSubscribersFlow(connection),
                ListTagSubscribersInput,
                SubscribersPage,
                "listTagSubscribers",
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
                    flow_id = f"kit-python-{operation}-{uuid4().hex}"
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
                flow = next(flow for flow, _, _, operation in flows if operation == "addSubscriberToSequence")
                flow_id = f"kit-enrollment-cap-{uuid4().hex}"
                pending.extend(uncertain["exchanges"])
                payload = dex.Value(dex.WireKind.JSON, json.dumps(uncertain["input"]))
                enrollment_input = codecs.resolve(AddSubscriberToSequenceInput).decode(payload)
                await dex_client.start_flow(flow, flow_id, enrollment_input)
                result = await asyncio.wait_for(dex_client.wait_for_flow(flow_id, timedelta(seconds=30)), 40)
                assert result.status == dex.FlowStatus.FAILED
                assert result.error_message and "uncertain" in result.error_message.lower()
                assert not pending
        finally:
            await worker.stop()
            await worker_task
            cache.close()
