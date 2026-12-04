# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Fail when the hand-written Python contract drifts from connector.yaml."""

import json
import re
import tomllib
from datetime import timedelta
from pathlib import Path

import dex
import pytest
import yaml
from dex_connectors.sdk import default_connector_step_execute_retry_policy

from dex_connectors.resend import models
from dex_connectors.resend._generated import definitions
from dex_connectors.resend.resendmock import Mock, get_email_default, send_email_default
from examples.welcome_email.flow import FLOW_TYPE, WelcomeEmailFlow

CONNECTOR_DIRECTORY = Path(__file__).resolve().parents[2]
PACKAGE_DIRECTORY = CONNECTOR_DIRECTORY / "python" / "src" / "dex_connectors" / "resend"


def _name(operation: str) -> str:
    return re.sub(r"(?<=[a-z0-9])([A-Z])", r"_\1", operation).upper()


def test_manifest_operations_branches_and_mocks() -> None:
    manifest = yaml.safe_load((CONNECTOR_DIRECTORY / "connector.yaml").read_text())
    package = tomllib.loads((CONNECTOR_DIRECTORY / "python" / "pyproject.toml").read_text())
    assert manifest["spec"]["languages"]["python"]["version"] == "v" + package["project"]["version"]
    assert package["project"]["name"] == "dex-connector-resend"
    python_operations = set(manifest["spec"]["languages"]["python"]["operations"])
    assert python_operations == {
        factory["operationId"]
        for factory in json.loads((PACKAGE_DIRECTORY / "dex-connector.json").read_text())["factories"]
    }
    operations = {
        operation["name"]: operation
        for operation in manifest["spec"]["operations"]
        if operation["name"] in python_operations
    }
    assert set(operations) == python_operations
    for name, operation in operations.items():
        definition = getattr(definitions, _name(name) + "_DEFINITION")
        kind = operation["kind"]
        operation = operations[definition.operation.operation_id]
        assert definition.operation.connector_id == manifest["metadata"]["name"]
        assert operation["kind"] == kind
        assert [
            (branch["id"], branch["description"], branch.get("optional", False))
            for branch in operation["branches"]
        ] == [(branch.id, branch.description, branch.optional) for branch in definition.branches or ()]
        is_limited = name in {
            "duplicateAutomation",
            "duplicateBroadcast",
            "duplicateTemplate",
            "createBroadcast",
            "createTemplate",
            "createAutomation",
            "createEvent",
            "createWebhook",
            "createDomain",
            "createDomainClaim",
            "createInboxLabel",
            "createSegment",
            "createTopic",
            "createContactProperty",
            "createContact",
            "createInbox",
            "createSuppression",
            "batchAddSuppressions",
            "sendBroadcast",
            "replayWebhookEvent",
            "sendEvent",
        }
        expected_execution: dict[str, object] = {"executeMethodTimeout": "30s", "durability": "async"}
        if is_limited:
            expected_execution.update(
                repeatOnUnknown="limited", durability="sync", maxSends=3, dispatchFence=True
            )
            assert definition.max_sends == 3
            assert definition.repeat_on_unknown.value == "limited"
        elif kind == "mutation" or "repeatOnUnknown" in operation["execution"]:
            expected_execution["repeatOnUnknown"] = "safe"
        assert operation["execution"] == expected_execution
        defaults = definition.step_defaults
        assert defaults.execute_method_timeout == timedelta(seconds=30)
        assert defaults.execute_durability == (1 if is_limited else 2)
        assert defaults.execute_retry == default_connector_step_execute_retry_policy()
    sent_mock = operations["sendEmail"]["mocks"][0]
    assert sent_mock["branch"] == send_email_default().branch
    sent = send_email_default().value
    assert sent is not None and sent_mock["output"] == {"id": sent.id}
    found_mock = operations["getEmail"]["mocks"][0]
    found = get_email_default().value
    assert found is not None and found_mock["branch"] == get_email_default().branch
    assert found_mock["output"] == {
        "id": found.id,
        "from": found.from_address,
        "to": list(found.to),
        "subject": found.subject,
        "created_at": found.created_at,
    }


def test_dex_connector_package_identity_and_factories() -> None:
    document = json.loads((PACKAGE_DIRECTORY / "dex-connector.json").read_text())
    manifest = yaml.safe_load((CONNECTOR_DIRECTORY / "connector.yaml").read_text())
    assert document["releaseTag"] == "connectors/resend/go/" + manifest["metadata"]["version"]
    assert document["package"]["version"] == manifest["spec"]["languages"]["python"]["version"][1:]
    for factory in document["factories"]:
        definition = getattr(definitions, _name(factory["operationId"]) + "_DEFINITION")
        assert factory["operationId"] == definition.operation.operation_id
        assert [(branch["id"], branch["optional"]) for branch in factory["branches"]] == [
            (branch.id, branch.optional) for branch in definition.branches or ()
        ]


def test_example_registers_with_mock_connection() -> None:
    flow = WelcomeEmailFlow(Mock().connection())
    assert flow.get_flow_type() == FLOW_TYPE
    dex.Registry([flow], allow_async_handlers=True)


@pytest.mark.parametrize(
    ("input_type", "wire_field", "wire_values"),
    [
        (models.SendEventInput, "payload", [{}, {"nested": [False, None]}]),
        (models.TemplateVariable, "fallback_value", [None, False, {}, []]),
        (models.AutomationStep, "config", [None, False, {}, []]),
    ],
)
def test_dex_codec_preserves_optional_provider_json(
    input_type: type[object], wire_field: str, wire_values: list[object]
) -> None:
    codec = dex.CodecRegistry().resolve(input_type)
    for wire in [{}, *({wire_field: value} for value in wire_values)]:
        model = codec.decode(dex.Value(dex.WireKind.JSON, json.dumps(wire)))
        data = codec.encode(model).data
        assert isinstance(data, (str, bytes))
        encoded = json.loads(data)
        assert (wire_field in encoded) == (wire_field in wire)
        if wire_field in wire:
            assert encoded[wire_field] == wire[wire_field]
