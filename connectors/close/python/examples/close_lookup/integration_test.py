# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Exercise the Close list and detail Steps on a running Dex service."""

import asyncio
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

from .call_inspection import CallInspection, CallInspectionFlow, CallPageSelection
from .contact_inspection import ContactInspection, ContactInspectionFlow, ContactPageSelection
from .email_inspection import EmailInspection, EmailInspectionFlow, EmailPageSelection
from .meeting_inspection import MeetingInspection, MeetingInspectionFlow, MeetingPageSelection
from .note_inspection import NoteInspection, NoteInspectionFlow, NotePageSelection
from .opportunity_inspection import OpportunityInspection, OpportunityInspectionFlow, OpportunityPageSelection
from .sms_inspection import SMSInspection, SMSInspectionFlow, SMSPageSelection
from .task_inspection import TaskInspection, TaskInspectionFlow, TaskPageSelection


@pytest.mark.parametrize(
    ("flow_type", "request_type", "outcome_type", "collection", "identity"),
    [
        (ContactInspectionFlow, ContactPageSelection, ContactInspection, "/contact/", "cont_sample"),
        (
            OpportunityInspectionFlow,
            OpportunityPageSelection,
            OpportunityInspection,
            "/opportunity/",
            "oppo_sample",
        ),
        (TaskInspectionFlow, TaskPageSelection, TaskInspection, "/task/", "task_sample"),
        (NoteInspectionFlow, NotePageSelection, NoteInspection, "/activity/note/", "acti_sample"),
        (CallInspectionFlow, CallPageSelection, CallInspection, "/activity/call/", "acti_sample"),
        (EmailInspectionFlow, EmailPageSelection, EmailInspection, "/activity/email/", "acti_sample"),
        (SMSInspectionFlow, SMSPageSelection, SMSInspection, "/activity/sms/", "acti_sample"),
        (
            MeetingInspectionFlow,
            MeetingPageSelection,
            MeetingInspection,
            "/activity/meeting/",
            "acti_sample",
        ),
    ],
)
async def test_lead_record_inspection(
    tmp_path: Path, flow_type: Any, request_type: Any, outcome_type: Any, collection: str, identity: str
) -> None:
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    reference = ConnectionRef("close", "close")
    row = {"id": identity, "lead_id": "lead_sample", "status_id": "stat_sample"}
    limit = {"/task/": 1000, "/opportunity/": 250}.get(collection, 0)
    paths: list[str] = []

    def answer(request: httpx.Request) -> httpx.Response:
        path = request.url.path.removeprefix("/api/v1")
        paths.append(path)
        if len(paths) == 1:
            return httpx.Response(503)
        if path == collection:
            assert request.url.params["lead_id"] == "lead_sample"
            assert request.url.params["_limit"] == str(limit or 100)
            if collection == "/task/":
                assert request.url.params["_type"] == "lead"
            rows = [] if request.url.params["_skip"] == "10" else [row]
            return httpx.Response(200, json={"data": rows, "has_more": False})
        assert path == collection + identity + "/"
        return httpx.Response(200, json=row)

    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http:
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
                for skip in (0, 10):
                    flow_id = f"close-inspection-{uuid4().hex}"
                    await client.start_flow(
                        flow, flow_id, request_type(lead_id="lead_sample", skip=skip, limit=limit)
                    )
                    result = await client.wait_for_flow(flow_id, timedelta(seconds=45))
                    assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                    record = result.single_output(outcome_type).record
                    if skip:
                        assert record is None
                    else:
                        assert record.id == identity
                        assert record.lead_id == "lead_sample"
            assert paths == [collection, collection, collection + identity + "/", collection]
        finally:
            await worker.stop()
            await serving
            cache.close()
            await connection.aclose()
