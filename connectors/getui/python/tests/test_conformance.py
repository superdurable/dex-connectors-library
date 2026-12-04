# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Replay Go-recorded Getui daily report scenarios."""

import sys
from contextlib import AsyncExitStack
from pathlib import Path
from typing import Any

import dex_connectors.sdk as sdk
import httpx
import pytest

import dex_connectors.getui as getui

ROOT = Path(__file__).parents[4]
sys.path.insert(0, str(ROOT / "conformance/runners/python"))
import connector_scenarios as conformance  # noqa: E402

SCENARIOS = conformance.load_scenarios(ROOT / "conformance/connectors/getui/scenarios.json")
CONNECTION = sdk.ConnectionRef("getui", "getui")


class _ReportReplay:
    def __init__(self, scope: AsyncExitStack) -> None:
        self.scope = scope
        self.client: getui.Client | None = None

    async def invoke(
        self,
        scenario: dict[str, Any],
        recorder: conformance.ExchangeRecorder,
        context: conformance.HeartbeatContext,
    ) -> object:
        if self.client is None:
            http = await self.scope.enter_async_context(
                httpx.AsyncClient(transport=httpx.MockTransport(recorder.answer))
            )
            self.client = getui.Client(
                getui.Config(max_response_bytes=16 if scenario["name"].endswith("oversized") else 1048576),
                conformance.static_credentials(
                    CONNECTION,
                    getui.Credentials(
                        "" if scenario["name"].endswith("defect") else "test-app",
                        sdk.SecretString("test-appkey"),
                        sdk.SecretString("test-mastersecret"),
                    ),
                ),
                http,
                lambda: context.fixed_clock,
            )
        call = sdk.Call(
            sdk.CallID(scenario["callId"]), CONNECTION, sdk.OperationRef("getui", "getDailyPushReport")
        )
        return await self.client.get_daily_push_report().invoke(
            call, getui.GetDailyPushReportInput(date=scenario["input"]["date"])
        )


@pytest.mark.parametrize("scenario", SCENARIOS, ids=lambda scenario: scenario["name"])
async def test_connector_conformance(scenario: dict[str, Any]) -> None:
    """Replay successive Dex attempts on one client, including its cached token."""
    async with AsyncExitStack() as scope:
        await conformance.replay(scenario, _ReportReplay(scope).invoke)
