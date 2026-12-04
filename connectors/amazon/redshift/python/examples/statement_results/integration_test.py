# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Real Dex Worker and Client verification for the Amazon Redshift Python Flow."""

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

from dex_connectors.amazon_redshift import (
    CancelStatementInput,
    Client,
    Config,
    Credentials,
    DescribeStatementInput,
    ExecuteStatementInput,
    GetStatementResultInput,
    ListStatementsInput,
    StatementCancellation,
    StatementIdentity,
    StatementPage,
    StatementResultPage,
    StatementStatus,
    new_connection,
)

from .flow import CONNECTION_NAME, StatementResultsFlow
from .management import CancelStatementFlow, DescribeStatementFlow, ExecuteStatementFlow, ListStatementsFlow


@pytest.mark.asyncio
async def test_statement_management_through_real_dex(tmp_path: Path) -> None:
    """Run the checked-in Flow across real Dex retry and persistence boundaries."""
    address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
    targets: list[str] = []
    submitted_tokens: list[str] = []
    statement_id = "d9b6c0c9-0747-4bf4-b142-e8883122f766"

    def answer(request: httpx.Request) -> httpx.Response:
        assert request.method == "POST" and request.url.path == "/"
        assert "redshift-data/aws4_request" in request.headers["Authorization"]
        target = request.headers["X-Amz-Target"].removeprefix("RedshiftData.")
        targets.append(target)
        body = json.loads(request.content)
        if target == "GetStatementResult":
            assert body == {"Id": statement_id}
            if targets.count(target) == 1:
                return httpx.Response(503)
            return httpx.Response(200, json={"Records": [[{"stringValue": "example"}]], "TotalNumRows": 1})
        if target == "ExecuteStatement":
            submitted_tokens.append(body.pop("ClientToken"))
            assert body == {
                "WorkgroupName": "example-workgroup",
                "Database": "dev",
                "Sql": "SELECT 1",
                "ResultFormat": "JSON",
            }
            if targets.count(target) == 1:
                return httpx.Response(503)
            return httpx.Response(200, json={"Id": statement_id})
        if target == "ListStatements":
            assert body == {"MaxResults": 2, "NextToken": "current"}
            return httpx.Response(
                200, json={"Statements": [{"Id": statement_id, "Status": "STARTED"}], "NextToken": "next"}
            )
        assert body == {"Id": statement_id}
        if target == "CancelStatement":
            return httpx.Response(200, json={"Status": False})
        assert target == "DescribeStatement"
        status = "ABORTED" if "CancelStatement" in targets else "STARTED"
        return httpx.Response(200, json={"Id": statement_id, "Status": status, "HasResultSet": False})

    reference = ConnectionRef("amazon-redshift", CONNECTION_NAME)
    credentials = Credentials(
        SecretString("AKIAREDSHIFTCONNECTOR"), SecretString("redshift-test-secret"), SecretString("")
    )
    async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http_client:
        provider = Client(
            Config(endpoint="http://127.0.0.1:12345", region="eu-west-1"),
            StaticCredentialProvider({reference: credentials}),
            http_client,
        )
        connection = new_connection(provider, reference)
        flow = StatementResultsFlow(connection)
        execute = ExecuteStatementFlow(connection)
        describe = DescribeStatementFlow(connection)
        list_statements = ListStatementsFlow(connection)
        cancel = CancelStatementFlow(connection)
        registry = dex.Registry([flow, execute, describe, list_statements, cancel], allow_async_handlers=True)
        cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
        worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
        worker_task = asyncio.create_task(worker.start())
        try:
            await worker.wait_pull_registered(timeout=15)
            async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
                flow_id = f"redshift-python-{uuid4().hex}"
                await client.start_flow(
                    flow,
                    flow_id,
                    GetStatementResultInput(statement_id=statement_id),
                )
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=25)), 30)
                assert result.status == dex.FlowStatus.COMPLETED, result.error_message
                assert result.single_output(StatementResultPage).records == ([{"stringValue": "example"}],)
                execute_id = f"redshift-execute-python-{uuid4().hex}"
                await client.start_flow(
                    execute, execute_id, ExecuteStatementInput("example-workgroup", "dev", "SELECT 1")
                )
                submitted = await client.wait_for_flow(execute_id, timedelta(seconds=25))
                assert submitted.status == dex.FlowStatus.COMPLETED, submitted.error_message
                assert submitted.single_output(StatementIdentity).id == statement_id
                assert (
                    len(submitted_tokens) == 2
                    and submitted_tokens[0] == submitted_tokens[1]
                    and submitted_tokens[0]
                )

                describe_id = f"redshift-describe-python-{uuid4().hex}"
                await client.start_flow(describe, describe_id, DescribeStatementInput(statement_id))
                described = await client.wait_for_flow(describe_id, timedelta(seconds=25))
                assert described.status == dex.FlowStatus.COMPLETED, described.error_message
                assert described.single_output(StatementStatus).status == "STARTED"

                list_id = f"redshift-list-python-{uuid4().hex}"
                await client.start_flow(list_statements, list_id, ListStatementsInput(2, "current"))
                listed = await client.wait_for_flow(list_id, timedelta(seconds=25))
                assert listed.status == dex.FlowStatus.COMPLETED, listed.error_message
                assert listed.single_output(StatementPage).next_token == "next"

                cancel_id = f"redshift-cancel-python-{uuid4().hex}"
                await client.start_flow(cancel, cancel_id, CancelStatementInput(statement_id))
                canceled = await client.wait_for_flow(cancel_id, timedelta(seconds=25))
                assert canceled.status == dex.FlowStatus.COMPLETED, canceled.error_message
                assert canceled.single_output(StatementCancellation).canceled
                assert targets == [
                    "GetStatementResult",
                    "GetStatementResult",
                    "ExecuteStatement",
                    "ExecuteStatement",
                    "DescribeStatement",
                    "ListStatements",
                    "CancelStatement",
                    "DescribeStatement",
                ]
        finally:
            await worker.stop()
            await worker_task
            cache.close()
            await connection.aclose()
