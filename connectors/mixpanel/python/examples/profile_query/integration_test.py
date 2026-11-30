# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Run both read operations through a Dex Worker and a local Mixpanel HTTP endpoint."""

import asyncio
import json
import os
from collections import Counter
from datetime import timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.parse import urlsplit
from uuid import uuid4

import dex
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.mixpanel import (
    Client,
    Config,
    Credentials,
    EventImportResult,
    ExportedEvent,
    ExportedEvents,
    QueriedProfiles,
    SavedCohort,
    SavedCohorts,
    new_connection,
)
from examples.event_track.flow import EventTrackFlow, EventTrackRequest
from examples.export_events.flow import ExportEventsFlow, ExportRequest
from examples.saved_cohorts.flow import CohortRequest, SavedCohortsFlow

from .flow import ProfileQueryFlow, ProfileRequest


async def test_query_retry_and_persisted_outputs(tmp_path: Path) -> None:
    requests: Counter[str] = Counter()
    import_bodies: list[bytes] = []

    class Provider(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            url = urlsplit(self.path)
            assert url.path == "/api/2.0/export"
            assert url.query == "from_date=2026-10-28&limit=1&project_id=12345&to_date=2026-10-28"
            assert self.headers["Authorization"] == "Basic dXNlcjpzZWNyZXQ="
            requests[url.path] += 1
            self.send_response(200)
            self.end_headers()
            self.wfile.write(
                b'{"event":"login","properties":{"time":9223372036854775807,"private":"omit"}}\n'
            )

        def do_POST(self) -> None:
            path = urlsplit(self.path)
            if path.path == "/import":
                assert path.query == "project_id=12345&strict=1"
                assert self.headers["Authorization"] == "Basic dXNlcjpzZWNyZXQ="
                body = self.rfile.read(int(self.headers["Content-Length"]))
                import_bodies.append(body)
                requests[path.path] += 1
                self.send_response(503 if len(import_bodies) == 1 else 200)
                self.end_headers()
                self.wfile.write(b'{"code":200,"status":"OK","num_records_imported":1}')
                return
            assert path.query == "project_id=12345"
            assert self.headers["Authorization"] == "Basic dXNlcjpzZWNyZXQ="
            body = self.rfile.read(int(self.headers.get("Content-Length", "0")))
            requests[path.path] += 1
            if path.path == "/api/query/engage":
                assert self.headers["Content-Type"] == "application/x-www-form-urlencoded"
                assert body == b"distinct_id=member+%2B%26"
                answer = (
                    b'{"status":"ok","results":[{"$distinct_id":1.2300e+20,'
                    b'"$properties":{"private":"omit"}}]}'
                )
            else:
                assert path.path == "/api/query/cohorts/list"
                assert body == b"" and "Content-Type" not in self.headers
                answer = b'[{"id":9223372036854775807,"name":"Signup","count":4},{"id":2,"name":"Other"}]'
            if requests[path.path] == 1:
                self.send_response(503)
                self.end_headers()
                return
            self.send_response(200)
            self.end_headers()
            self.wfile.write(answer)

        def log_message(self, format: str, *args: object) -> None:
            pass

    with ThreadingHTTPServer(("127.0.0.1", 0), Provider) as provider:
        thread = Thread(target=provider.serve_forever)
        thread.start()
        try:
            reference = ConnectionRef("mixpanel", "mixpanel")
            credentials = Credentials(SecretString("user"), SecretString("secret"))
            connection = new_connection(
                Client(
                    Config(
                        12345,
                        base_url=f"http://127.0.0.1:{provider.server_port}",
                        export_base_url=f"http://127.0.0.1:{provider.server_port}/api/2.0",
                        query_base_url=f"http://127.0.0.1:{provider.server_port}/api/query",
                    ),
                    StaticCredentialProvider({reference: credentials}),
                ),
                reference,
            )
            profile, cohorts = ProfileQueryFlow(connection), SavedCohortsFlow(connection)
            export = ExportEventsFlow(connection)
            track = EventTrackFlow(connection)
            registry = dex.Registry([profile, cohorts, export, track], allow_async_handlers=True)
            address = os.environ["DEX_FLOW_SERVICE_ADDRESS"]
            cache = dex.open_blob_cache(dex.BlobCacheConfig(str(tmp_path / "blobs"), 1 << 24))
            worker = dex.AsyncWorker(registry, cache, dex.WorkerOptions(server_address=address))
            task = asyncio.create_task(worker.start())
            try:
                await worker.wait_pull_registered(timeout=15)
                async with dex.AsyncClient(
                    registry, cache, dex.ClientOptions(server_address=address)
                ) as client:
                    profile_id, cohorts_id = f"profile-{uuid4().hex}", f"cohorts-{uuid4().hex}"
                    await client.start_flow(profile, profile_id, ProfileRequest("member +&"))
                    await client.start_flow(cohorts, cohorts_id, CohortRequest(1))
                    profile_result, cohort_result = await asyncio.gather(
                        client.wait_for_flow(profile_id, timedelta(seconds=30)),
                        client.wait_for_flow(cohorts_id, timedelta(seconds=30)),
                    )
                    assert profile_result.single_output(QueriedProfiles) == QueriedProfiles(("1.2300e+20",))
                    assert cohort_result.single_output(SavedCohorts) == SavedCohorts(
                        (SavedCohort(2**63 - 1, "Signup", 4),)
                    )
                    export_id = f"export-{uuid4().hex}"
                    await client.start_flow(export, export_id, ExportRequest("2026-10-28", "2026-10-28", 1))
                    exported = await client.wait_for_flow(export_id, timedelta(seconds=30))
                    assert exported.single_output(ExportedEvents) == ExportedEvents(
                        (ExportedEvent("login", "", 2**63 - 1, ""),)
                    )
                    track_id = f"track-{uuid4().hex}"
                    await client.start_flow(track, track_id, EventTrackRequest("login", "member", 2**63 - 1))
                    imported = await client.wait_for_flow(track_id, timedelta(seconds=30))
                    assert imported.single_output(EventImportResult).imported
                    assert len(import_bodies) == 2 and import_bodies[0] == import_bodies[1]
                    properties = json.loads(import_bodies[0])[0]["properties"]
                    assert properties["time"] == 2**63 - 1 and len(properties["$insert_id"]) == 36
                    assert requests == {
                        "/import": 2,
                        "/api/query/engage": 2,
                        "/api/query/cohorts/list": 2,
                        "/api/2.0/export": 1,
                    }
            finally:
                await worker.stop()
                await task
                cache.close()
                await connection.aclose()
        finally:
            provider.shutdown()
            thread.join()
