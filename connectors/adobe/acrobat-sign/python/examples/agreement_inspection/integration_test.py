# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex Worker and Client verification for the AcrobatSign Python Flow."""

import asyncio
import json
import os
from datetime import timedelta
from pathlib import Path
from uuid import uuid4

import dex
import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.adobe_acrobat_sign import (
    AgreementPage,
    AgreementStatus,
    AgreementVisibility,
    CancelAgreementInput,
    CancelledAgreement,
    Client,
    Config,
    CreateAgreementReminderInput,
    CreatedAgreementReminder,
    Credentials,
    GetAgreementInput,
    ListAgreementsInput,
    UpdateAgreementVisibilityInput,
    new_connection,
)

from .flow import CONNECTION_NAME, AgreementInspectionFlow
from .management import (
    AgreementCancellationFlow,
    AgreementListingFlow,
    AgreementVisibilityFlow,
    SigningReminderFlow,
)


@pytest.mark.asyncio
async def test_agreement_inspection_retries_503(tmp_path: Path) -> None:
    """Run the checked-in Flow across real Dex retry and persistence boundaries."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    requests: list[httpx.Request] = []
    agreement_id = "3AAABLblqZNOTREALAGREEMENTID5_BjiH"
    agreement_path = f"/api/rest/v6/agreements/{agreement_id}"
    agreement = {"id": agreement_id, "name": "Example agreement", "status": "OUT_FOR_SIGNATURE"}
    reminder_attempts = 0
    cancelled = False

    def answer(request: httpx.Request) -> httpx.Response:
        nonlocal reminder_attempts, cancelled
        requests.append(request)
        assert request.headers["Authorization"] == "Bearer sample-acrobat-sign-integration-key"
        if len(requests) == 1:
            return httpx.Response(503)
        path = request.url.path
        if path == "/api/rest/v6/baseUris":
            return httpx.Response(200, json={"apiAccessPoint": "http://127.0.0.1:12345/"})
        if path == "/api/rest/v6/agreements":
            assert request.url.params["pageSize"] == "2"
            return httpx.Response(
                200, json={"userAgreementList": [agreement], "page": {"nextCursor": "next=="}}
            )
        if path == agreement_path + "/me/visibility":
            assert request.method == "PUT"
            assert json.loads(request.content) == {"visibility": "HIDE"}
            return httpx.Response(204)
        if path == agreement_path + "/reminders":
            assert request.method == "POST"
            assert json.loads(request.content) == {
                "recipientParticipantIds": ["test-participant"],
                "status": "ACTIVE",
            }
            reminder_attempts += 1
            if reminder_attempts == 1:
                return httpx.Response(503)
            return httpx.Response(201, json={"id": "test-reminder"})
        if path == agreement_path + "/state":
            assert request.method == "PUT"
            assert json.loads(request.content) == {"state": "CANCELLED"}
            cancelled = True
            return httpx.Response(204)
        assert request.method == "GET" and path == agreement_path
        return httpx.Response(
            200, json={**agreement, "status": "CANCELLED" if cancelled else "OUT_FOR_SIGNATURE"}
        )

    reference = ConnectionRef("adobe-acrobat-sign", CONNECTION_NAME)
    credentials = Credentials(SecretString("sample-acrobat-sign-integration-key"))
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(base_url="http://127.0.0.1:12345/api/rest/v6"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flow = AgreementInspectionFlow(connection)
        listing = AgreementListingFlow(connection)
        visibility = AgreementVisibilityFlow(connection)
        reminder = SigningReminderFlow(connection)
        cancellation = AgreementCancellationFlow(connection)
        registry = dex.Registry(
            [flow, listing, visibility, reminder, cancellation], allow_async_handlers=True
        )
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"adobe-acrobat-sign-python-{uuid4().hex}"
                await client.start_flow(
                    flow, flow_id, GetAgreementInput(agreement_id="3AAABLblqZNOTREALAGREEMENTID5_BjiH")
                )
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert result.single_output(AgreementStatus).id == "3AAABLblqZNOTREALAGREEMENTID5_BjiH"
                assert result.single_output(AgreementStatus).status == "OUT_FOR_SIGNATURE"
                assert len(requests) == 3

                listing_id = f"adobe-listing-{uuid4().hex}"
                await client.start_flow(listing, listing_id, ListAgreementsInput(page_size=2))
                listed = await client.wait_for_flow(listing_id, timedelta(seconds=25))
                assert listed.status == dex.FlowStatus.COMPLETED, listed.error_message
                assert listed.single_output(AgreementPage) == AgreementPage(
                    (AgreementStatus(agreement_id, "Example agreement", "OUT_FOR_SIGNATURE"),), "next=="
                )

                visibility_id = f"adobe-visibility-{uuid4().hex}"
                await client.start_flow(
                    visibility, visibility_id, UpdateAgreementVisibilityInput(agreement_id, "HIDE")
                )
                updated = await client.wait_for_flow(visibility_id, timedelta(seconds=25))
                assert updated.status == dex.FlowStatus.COMPLETED, updated.error_message
                assert updated.single_output(AgreementVisibility) == AgreementVisibility(agreement_id, "HIDE")

                reminder_id = f"adobe-reminder-{uuid4().hex}"
                await client.start_flow(
                    reminder, reminder_id, CreateAgreementReminderInput(agreement_id, ("test-participant",))
                )
                reminded = await client.wait_for_flow(reminder_id, timedelta(seconds=25))
                assert reminded.status == dex.FlowStatus.COMPLETED, reminded.error_message
                assert reminded.single_output(CreatedAgreementReminder) == CreatedAgreementReminder(
                    "test-reminder"
                )
                assert reminder_attempts == 2

                for expected_methods in (["GET", "PUT"], ["GET"]):
                    start = len(requests)
                    cancellation_id = f"adobe-cancellation-{uuid4().hex}"
                    await client.start_flow(cancellation, cancellation_id, CancelAgreementInput(agreement_id))
                    completed = await client.wait_for_flow(cancellation_id, timedelta(seconds=25))
                    assert completed.status == dex.FlowStatus.COMPLETED, completed.error_message
                    assert completed.single_output(CancelledAgreement) == CancelledAgreement(
                        agreement_id, "CANCELLED"
                    )
                    assert [request.method for request in requests[start:]] == expected_methods
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
