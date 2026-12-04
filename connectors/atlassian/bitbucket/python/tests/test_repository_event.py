# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Compare the Bitbucket projection with Go's exact identifier and ref payloads."""

import json
from datetime import UTC, datetime
from pathlib import Path

import pytest
from dex import CodecRegistry
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider
from dex_connectors.sdk.webhooktrigger import WebhookRequest

from dex_connectors.atlassian_bitbucket import (
    Client,
    Config,
    Credentials,
    RepositoryEvent,
    RepositoryEventReceivedTriggerConfiguration,
    new_connection,
    repository_event_keys,
    repository_event_received_webhook_endpoint,
    validate_repository_event_received_trigger_configuration,
)
from dex_connectors.atlassian_bitbucket.triggers import _decode_request

CASES = json.loads((Path(__file__).parents[2] / "go/testdata/repository_event_projection.json").read_text())


@pytest.mark.parametrize("case", CASES, ids=lambda case: case["name"])
def test_go_event_projection(case):
    received = datetime(2026, 1, 2, 3, 4, 5, tzinfo=UTC)
    request = WebhookRequest(
        "https://example.test/bitbucket",
        (("x-event-key", case["key"]), ("x-request-uuid", case["uuid"])),
        case["body"].encode(),
        received,
    )
    if case["decision"] == "malformed":
        with pytest.raises(ValueError):
            _decode_request(request)
        return
    event = _decode_request(request)
    if case["decision"] == "ignored":
        assert event is None
        return
    assert event is not None
    assert event.id == case["eventId"]
    assert event.occurred_at == received
    assert json.loads(CodecRegistry().resolve(RepositoryEvent).encode(event.payload).data) == case["payload"]


def test_event_filter():
    validate_repository_event_received_trigger_configuration(RepositoryEventReceivedTriggerConfiguration())
    validate_repository_event_received_trigger_configuration(
        RepositoryEventReceivedTriggerConfiguration(repository_event_keys())
    )
    for invalid in [("repo:fork", "repo:fork"), ("not-supported",)]:
        with pytest.raises(ValueError):
            validate_repository_event_received_trigger_configuration(
                RepositoryEventReceivedTriggerConfiguration(invalid)
            )


@pytest.mark.asyncio
async def test_oauth_credential_cannot_sign_webhooks_and_body_limit_is_enforced():
    reference = ConnectionRef("bitbucket", "bitbucket")
    credentials = StaticCredentialProvider({reference: Credentials(SecretString("inert-oauth-token"))})
    connection = new_connection(Client(Config(max_response_bytes=16), credentials), reference)
    try:
        endpoint = repository_event_received_webhook_endpoint(connection)
        unavailable = await endpoint.handle_request("POST", "/", (), b"{}")
        assert unavailable.status == 503
        oversized = await endpoint.handle_request("POST", "/", (), b"x" * 17)
        assert oversized.status == 413
    finally:
        await connection.aclose()
