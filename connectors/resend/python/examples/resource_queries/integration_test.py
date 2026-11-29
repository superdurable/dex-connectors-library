# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Exercise every Resend Query through real Dex and a retrying HTTP provider."""

import asyncio
import json
import os
from datetime import timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from typing import Any, cast
from urllib.parse import parse_qsl, unquote, urlsplit
from uuid import uuid4

import dex
import pytest
from dex_connectors.sdk.projectconfig import load_from_environment

import dex_connectors.resend as resend

from .duplicate_template import DuplicateTemplateFlow
from .flows import resource_flows

Key = tuple[str, str, tuple[tuple[str, str], ...]]


class _RecordedProvider(ThreadingHTTPServer):
    def __init__(self) -> None:
        super().__init__(("127.0.0.1", 0), _Request)
        self.recorded_exchanges: list[dict[str, Any]] | None = None
        self.unknown_template: Key = ("POST", "/templates/unconfirmed/duplicate", ())
        self.recovery_requests: list[str] = []
        self.replies: dict[Key, bytes] = {}
        self.delivery_keys: dict[Key, str | None] = {}
        self.expected_bodies: dict[Key, object] = {}
        self.attempts: dict[Key, int] = {}


class _Request(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        self._reply()

    def do_PUT(self) -> None:
        self._reply()

    def do_PATCH(self) -> None:
        self._reply()

    def do_POST(self) -> None:
        self._reply()

    def do_DELETE(self) -> None:
        self._reply()

    def _reply(self) -> None:
        provider = cast(_RecordedProvider, self.server)
        uri = urlsplit(self.path)
        key = (self.command, unquote(uri.path), tuple(sorted(parse_qsl(uri.query, keep_blank_values=True))))
        if provider.recorded_exchanges is not None:
            if not provider.recorded_exchanges:
                self.send_error(422, "extra provider request")
                return
            exchange = provider.recorded_exchanges.pop(0)
            query = tuple(sorted((k, v) for k, values in exchange.get("query", {}).items() for v in values))
            payload = self.rfile.read(int(self.headers.get("Content-Length", "0")))
            if (
                key != (exchange["method"], exchange["path"], query)
                or (json.loads(payload) if payload else None) != exchange.get("requestBody")
                or self.headers.get("Authorization") != "Bearer test-secret-token"
                or self.headers.get("Idempotency-Key") is not None
            ):
                self.send_error(422, "unexpected read-back request")
                return
            body = exchange["body"].encode()
            self.send_response(exchange["status"])
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        body = provider.replies.get(key)
        if self.headers.get("Authorization") != "Bearer test-secret-token" or body is None:
            self.send_error(400)
            return
        sent_key = self.headers.get("Idempotency-Key")
        if key in provider.delivery_keys:
            if (
                not sent_key
                or len(sent_key) > 256
                or (provider.delivery_keys[key] is not None and provider.delivery_keys[key] != sent_key)
            ):
                self.send_error(422, "unstable idempotency key")
                return
            provider.delivery_keys[key] = sent_key
        elif sent_key is not None:
            self.send_error(422, "unexpected idempotency key")
            return
        if key in provider.expected_bodies:
            length = int(self.headers.get("Content-Length", "0"))
            payload = self.rfile.read(length)
            if not payload or json.loads(payload) != provider.expected_bodies[key]:
                self.send_error(422, "unexpected update body")
                return
        count = provider.attempts.get(key, 0) + 1
        provider.attempts[key] = count
        status = 500 if key == provider.unknown_template else 200
        if uri.path.startswith("/broadcasts/recovery-broadcast"):
            provider.recovery_requests.append(self.command)
            status = (500 if self.command == "POST" else 503) if count == 1 else 200
        else:
            status = 503 if count == 1 else status
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args: object) -> None:
        pass


@pytest.mark.asyncio
async def test_resource_flows_retry_and_return_go_outputs(tmp_path: Path) -> None:
    """Assert decoded results and request counts for every registered resource Flow."""
    address = os.environ.get("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801")
    fixture = Path(
        os.environ.get(
            "CONNECTOR_CONFORMANCE_FIXTURE",
            Path(__file__).resolve().parents[5] / "conformance/connectors/resend/scenarios.json",
        )
    )
    rows = json.loads(fixture.read_text())["scenarios"]
    scenarios = {row["operation"]: row for row in rows if row["name"] == row["operation"] + "-success"}
    scenarios.update({row["operation"]: row for row in rows if row["name"].endswith("-workerUpdate")})
    provider = _RecordedProvider()
    thread = Thread(target=provider.serve_forever, daemon=True)
    thread.start()
    settings = tmp_path / "connections.json"
    project_settings = {
        "schemaVersion": "connectors.dex.dev/local-connections/v1alpha1",
        "connections": [
            {
                "connectorId": "resend",
                "provider": "resend",
                "connectionName": "resend",
                "modulePath": "github.com/superdurable/dex-connectors-library/connectors/resend/go",
                "configuration": {"baseUrl": f"http://127.0.0.1:{provider.server_port}"},
                "credentials": {"api_key": "test-secret-token"},
            }
        ],
    }
    with open(settings, "x", opener=lambda path, flags: os.open(path, flags, 0o600)) as output:
        json.dump(project_settings, output)
    project = await load_from_environment({"DEX_CONNECTOR_CONFIG_FILE": str(settings)})
    connection = resend.new_project_connection(project, "resend")
    flows = resource_flows(connection)
    flows["duplicateTemplate"] = DuplicateTemplateFlow(connection, max_sends=2)
    registry = dex.Registry(list(flows.values()), allow_async_handlers=True)
    cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
    worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
    serving = asyncio.create_task(worker.start())
    try:
        for operation in flows:
            exchange = scenarios[operation]["exchanges"][0]
            query = tuple(
                sorted((key, value) for key, values in exchange.get("query", {}).items() for value in values)
            )
            key = (exchange["method"], exchange["path"], query)
            assert key not in provider.replies
            if exchange["keyMode"] == "derived":
                provider.delivery_keys[key] = None
            provider.replies[key] = exchange["body"].encode()
            if "requestBody" in exchange:
                provider.expected_bodies[key] = exchange["requestBody"]
        await worker.wait_pull_registered(timeout=30)
        async with dex.AsyncClient(registry, cache, dex.ClientOptions(server_address=address)) as client:
            for operation, flow in flows.items():
                row = scenarios[operation]
                shared_input_types = {
                    "addContactToSegment": resend.ContactSegmentInput,
                    "removeContactFromSegment": resend.ContactSegmentInput,
                    "addInboxThreadLabels": resend.ChangeInboxThreadLabelsInput,
                    "setInboxThreadLabels": resend.ChangeInboxThreadLabelsInput,
                }
                input_type = shared_input_types.get(operation) or getattr(
                    resend, operation[:1].upper() + operation[1:] + "Input"
                )
                payload = (
                    dex.CodecRegistry()
                    .resolve(input_type)
                    .decode(dex.Value(dex.WireKind.JSON, json.dumps(row["input"])))
                )
                flow_id = f"resend-{operation}-{uuid4().hex}"
                await client.start_flow(flow, flow_id, payload)
                result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=30)), 35)
                assert result.status == dex.FlowStatus.COMPLETED, (operation, result.error_message)
                assert result.single_output(dict[str, Any]) == row["expected"]["output"], operation
            assert provider.attempts == dict.fromkeys(provider.replies, 2)
            for operation, input_type in (
                ("createSegment", resend.CreateSegmentInput),
                ("createBroadcast", resend.CreateBroadcastInput),
                ("createTemplate", resend.CreateTemplateInput),
                ("createAutomation", resend.CreateAutomationInput),
                ("createWebhook", resend.CreateWebhookInput),
                ("createEvent", resend.CreateEventInput),
            ):
                recovery = next(row for row in rows if row["name"] == operation + "-restart-paginated-lookup")
                provider.recorded_exchanges = recovery["exchanges"].copy()
                flow_id = f"resend-paginated-{uuid4().hex}"
                payload = (
                    dex.CodecRegistry()
                    .resolve(input_type)
                    .decode(dex.Value(dex.WireKind.JSON, json.dumps(recovery["input"])))
                )
                await client.start_flow(flows[operation], flow_id, payload)
                result = await client.wait_for_flow(flow_id, timedelta(seconds=30))
                assert result.single_output(dict[str, Any]) == recovery["expected"]["output"]
                assert provider.recorded_exchanges == []
            provider.recorded_exchanges = None
            provider.replies[("POST", "/broadcasts/recovery-broadcast/send", ())] = (
                b'{"id":"recovery-broadcast"}'
            )
            provider.replies[("GET", "/broadcasts/recovery-broadcast", ())] = (
                b'{"id":"recovery-broadcast","status":"draft"}'
            )
            recovery_id = f"resend-broadcast-recovery-{uuid4().hex}"
            await client.start_flow(
                flows["sendBroadcast"], recovery_id, resend.SendBroadcastInput(id="recovery-broadcast")
            )
            recovered = await client.wait_for_flow(recovery_id, timedelta(seconds=30))
            assert recovered.status == dex.FlowStatus.COMPLETED, recovered.error_message
            assert recovered.single_output(dict[str, Any]) == {"id": "recovery-broadcast"}
            assert provider.recovery_requests == ["POST", "GET", "GET", "POST"]
            provider.replies[provider.unknown_template] = b"{}"
            flow_id = f"resend-unknown-template-{uuid4().hex}"
            await client.start_flow(
                flows["duplicateTemplate"], flow_id, resend.DuplicateTemplateInput(id="unconfirmed")
            )
            result = await asyncio.wait_for(client.wait_for_flow(flow_id, timedelta(seconds=30)), 35)
            assert result.status == dex.FlowStatus.FAILED
            assert result.error_message and "uncertain" in result.error_message.lower()
            assert provider.attempts[provider.unknown_template] == 3
    finally:
        await worker.stop()
        await serving
        cache.close()
        await connection.aclose()
        await project.close()
        provider.shutdown()
        provider.server_close()
        thread.join()
