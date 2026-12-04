# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Replay Go-recorded GitHub provider scenarios."""

import sys
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path

import dex_connectors.sdk as sdk
import pytest

import dex_connectors.github as github

ROOT = Path(__file__).parents[4]
sys.path.insert(0, str(ROOT / "conformance/runners/python"))
from connector_scenarios import PythonOperationAdapter, load_scenarios, replay  # noqa: E402

# The GitHub Projects operations are Go and TypeScript only; replay what this package implements.
PYTHON_OPERATIONS = {
    "getAuthenticatedProfile", "listPublicRepositories", "listMergedPullRequests", "listPullRequestFiles",
    "listReleases", "listCommits", "listIssues", "createIssue", "setIssueState", "replaceIssueLabels",
    "createIssueComment",
}
SCENARIOS = [
    scenario
    for scenario in load_scenarios(ROOT / "conformance/connectors/github/scenarios.json")
    if scenario["operation"] in PYTHON_OPERATIONS
]
CONNECTION = sdk.ConnectionRef("github", "github")


class _RejectedCredentialSource:
    def __init__(self, credentials: github.Credentials) -> None:
        self.credentials = credentials

    async def resolve(self, call: sdk.Call) -> github.Credentials:
        return replace(self.credentials, access_token=sdk.SecretString("rejected-token"))

    async def resolve_after_rejection(self, call: sdk.Call) -> github.Credentials:
        return replace(self.credentials, access_token=sdk.SecretString("replacement-token"))


def _client(http_client: object, recorder: object) -> github.Client:
    token = "" if recorder.scenario["name"] == "getAuthenticatedProfile-defect" else "manifest-access-token"
    name = recorder.scenario["name"]
    is_write = recorder.scenario["operation"] in (
        "createIssue",
        "setIssueState",
        "replaceIssueLabels",
        "createIssueComment",
    )
    auth_method_id = "github-oauth"
    if name.endswith("-repository-method") or (is_write and not name.endswith("-public-method")):
        auth_method_id = "github-oauth-repository"
    if name.endswith("-projects-method"):
        auth_method_id = "github-oauth-projects"
    credentials = github.Credentials(
        auth_method_id=auth_method_id,
        oauth_client_id="manifest-client-id",
        oauth_client_secret=sdk.SecretString("manifest-client-secret"),
        access_token=sdk.SecretString(token),
        refresh_token=sdk.SecretString(""),
    )
    return github.Client(
        github.Config(
            base_url="http://127.0.0.1:12345",
            max_response_bytes=100 if "-oversized" in recorder.scenario["name"] else 2097152,
        ),
        _RejectedCredentialSource(credentials)
        if recorder.scenario["name"].endswith("-refresh-after-rejection")
        else sdk.StaticCredentialProvider({CONNECTION: credentials}),
        http_client,
        lambda: datetime(2026, 1, 2, 3, 4, 5, tzinfo=UTC),
    )


ADAPTER = PythonOperationAdapter("github", CONNECTION, github, _client, with_context=True)


@pytest.mark.parametrize("scenario", SCENARIOS, ids=lambda scenario: scenario["name"])
async def test_connector_conformance(scenario: dict[str, object]) -> None:
    """Check provider requests, Query and Mutation outcomes and checkpoints against Go."""
    await replay(scenario, ADAPTER.invoke)
