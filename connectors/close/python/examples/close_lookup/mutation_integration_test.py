# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Exercise every Close Mutation through a real Dex Worker and Go-recorded HTTP exchanges."""

import asyncio
import json
import os
from datetime import timedelta
from pathlib import Path
from typing import Any
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors import close

from .draft_send import DraftSendFlow, DraftSendSelection
from .resource_creation import CreationFlow, CreationSelection
from .resource_deletion import DeletionFlow, DeletionSelection
from .resource_update import UpdateFlow, UpdateSelection

_RECORDINGS = Path(__file__).resolve().parents[5] / "conformance/connectors/close/scenarios.json"


class _RecordedExchange:
    def __init__(self) -> None:
        self.pending: list[dict[str, Any]] = []
        self.observed: list[tuple[str, str, object]] = []

    def answer(self, request: httpx.Request) -> httpx.Response:
        self.observed.append(
            (request.method, request.url.path, json.loads(request.content) if request.content else None)
        )
        if not self.pending:
            return httpx.Response(400, json={"error": "unexpected request"})
        exchange = self.pending.pop(0)
        return httpx.Response(exchange["status"], text=exchange["body"], headers=exchange["headers"])


@pytest.mark.parametrize(
    ("flow_type", "selection_type", "names"),
    [
        (
            CreationFlow,
            CreationSelection,
            [
                "createLead-created",
                "createContact-created",
                "createOpportunity-created",
                "createTask-created",
                "createNote-created",
                "logCall-logged",
                "createEmail-created",
                "createSMS-created",
                "createLead-uncertain",
            ],
        ),
        (
            UpdateFlow,
            UpdateSelection,
            [
                "update"
                + kind
                + (
                    "-explicit-replacement"
                    if kind == "Opportunity"
                    else "-confirm-after-unavailable-and-refusal"
                    if kind == "Lead"
                    else "-updated"
                )
                for kind in (
                    "Lead",
                    "Contact",
                    "Opportunity",
                    "Task",
                    "Note",
                    "Call",
                    "EmailDraft",
                    "SMSDraft",
                    "Meeting",
                )
            ],
        ),
        (
            DeletionFlow,
            DeletionSelection,
            [
                "delete" + kind + "-confirm-after-unknown-and-404"
                for kind in (
                    "Lead",
                    "Contact",
                    "Opportunity",
                    "Task",
                    "Note",
                    "Call",
                    "Email",
                    "SMS",
                    "Meeting",
                )
            ],
        ),
        (
            DraftSendFlow,
            DraftSendSelection,
            [
                "sendEmailDraft-read-after-unknown-sent",
                "sendSMSDraft-read-after-unknown-sent",
                "sendSMSDraft-read-after-unknown-missing",
            ],
        ),
    ],
)
async def test_close_mutation_steps(
    tmp_path: Path, flow_type: Any, selection_type: Any, names: list[str]
) -> None:
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    cases = {case["name"]: case for case in json.loads(_RECORDINGS.read_bytes())["scenarios"]}
    reference = ConnectionRef("close", "close")
    exchanges = _RecordedExchange()
    async with httpx.AsyncClient(transport=httpx.MockTransport(exchanges.answer)) as http:
        provider = close.Client(
            close.Config(base_url="http://127.0.0.1:21244/api/v1"),
            StaticCredentialProvider({reference: close.Credentials(SecretString("example-key"))}),
            http,
        )
        connection = close.new_connection(provider, reference)
        flow = flow_type(connection)
        registry = dex.Registry([flow], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        serving = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=20)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                for name in names:
                    case = cases[name]
                    exchanges.pending = list(case["exchanges"])
                    exchanges.observed.clear()
                    payload = dex.Value(dex.WireKind.JSON, json.dumps({case["operation"]: case["input"]}))
                    selection = dex.CodecRegistry().resolve(selection_type).decode(payload)
                    flow_id = "close-mutation-" + uuid4().hex
                    await client.start_flow(flow, flow_id, selection)
                    result = await client.wait_for_flow(flow_id, timedelta(seconds=50))
                    assert not exchanges.pending, (name, result.error_message)
                    assert exchanges.observed == [
                        (ex["method"], ex["path"], ex.get("requestBody")) for ex in case["exchanges"]
                    ], name
                    if case["expected"]["uncertain"]:
                        assert result.status == dex.FlowStatus.FAILED, name
                        assert "uncertain" in (result.error_message or "").lower(), result.error_message
                    else:
                        assert result.status == dex.FlowStatus.COMPLETED, (name, result.error_message)
                        assert result.single_output(dict[str, object]) == case["expected"]["output"], name
        finally:
            await worker.stop()
            await serving
            cache.close()
            await connection.aclose()
