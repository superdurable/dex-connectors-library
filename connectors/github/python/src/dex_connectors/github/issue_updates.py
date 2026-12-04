# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Repeat-safe updates to GitHub issue state and labels."""

import unicodedata
from dataclasses import replace
from datetime import UTC, datetime
from typing import Any, TypeVar
from urllib.parse import urlsplit

import httpx
from dex_connectors.sdk import (
    Call,
    CallID,
    FailureKind,
    IdempotencyKey,
    MutationAttempt,
    Receipt,
)
from dex_connectors.sdk.providerhttp import ProviderTransportError

from ._generated import definitions
from .client import Client, _can_write_issues, _decode, _failure, _Oversized, _Response
from .issues import _issue_fields, _names, _record
from .models import ReplacedIssueLabels, ReplaceIssueLabelsInput, SetIssueStateInput, UpdatedIssueState
from .operations import _repository_coordinates

Output = TypeVar("Output", UpdatedIssueState, ReplacedIssueLabels)


class _IssueUpdate:
    operation_id: str

    def __init__(self, client: Client) -> None:
        self.client = client

    def idempotency_key(self, call_id: CallID, input: Any) -> IdempotencyKey:
        """Record the stable Call ID in the receipt for this repeat-safe request."""
        return IdempotencyKey(call_id)

    def _invalid(self, requested: Output, error: ValueError) -> MutationAttempt[Output]:
        return MutationAttempt.branch_result(
            "defect", requested, Receipt(), _failure(self.operation_id, FailureKind.VALIDATION, str(error))
        )

    async def _update(
        self,
        call: Call,
        requested: Output,
        method: str,
        path: str,
        payload: dict[str, Any],
    ) -> _Response | MutationAttempt[Output]:
        credential, early = await self.client._credential(call, self.operation_id, requested)
        if early is not None:
            failure = _failure(
                self.operation_id,
                FailureKind.AUTHENTICATION,
                "GitHub authorization is unavailable or revoked",
            )
            if early.kind == "retry":
                return MutationAttempt.retry(failure)
            return MutationAttempt.branch_result("defect", requested, Receipt(), failure)
        assert credential is not None
        if not _can_write_issues(credential.value.auth_method_id):
            return MutationAttempt.branch_result(
                "insufficientScope",
                requested,
                Receipt(),
                _failure(
                    self.operation_id,
                    FailureKind.AUTHORIZATION,
                    "GitHub issue updates require repository authorization",
                ),
            )
        try:
            response = await self.client._send(call, credential, method, path, payload=payload)
        except _Oversized:
            return MutationAttempt.retry(
                _failure(
                    self.operation_id,
                    FailureKind.RESPONSE_TOO_LARGE,
                    "GitHub response exceeded the size limit",
                )
            )
        except (ProviderTransportError, httpx.HTTPError, ValueError):
            return MutationAttempt.retry(
                _failure(self.operation_id, FailureKind.TRANSPORT, "GitHub issue update did not complete")
            )

        classified = self.client._classify(self.operation_id, response, requested)
        if classified is None:
            return response
        assert classified.failure is not None
        if classified.kind == "retry" or response.status not in (400, 401, 403, 404, 411, 413, 414, 415, 422):
            return MutationAttempt.retry(classified.failure, classified.retry_after_seconds)
        failure = classified.failure
        if response.status in (400, 422):
            failure = _failure(self.operation_id, FailureKind.VALIDATION, "GitHub rejected the issue update")
        return MutationAttempt.branch_result(classified.branch, requested, response.receipt(), failure)


def _issue_path(owner: str, repository: str, number: int) -> str:
    owner, repository = _repository_coordinates(owner, repository)
    if number <= 0:
        raise ValueError("GitHub issue number must be positive")
    return f"/repos/{owner}/{repository}/issues/{number}"


class SetIssueStateOperation(_IssueUpdate):
    """Set one issue to open or closed, optionally changing its state reason."""

    operation_id = "setIssueState"

    def definition(self) -> Any:
        """Return the manifest's state update contract."""
        return definitions.SET_ISSUE_STATE_DEFINITION

    async def invoke(self, call: Call, input: SetIssueStateInput) -> MutationAttempt[UpdatedIssueState]:
        """Repeat an absolute state update on transport, server, or unusable-response failures."""
        requested = UpdatedIssueState(number=max(0, input.issue_number))
        try:
            path = _issue_path(input.owner, input.repository, input.issue_number)
            state, reason = input.state.strip(), input.state_reason.strip()
            reasons = {"open": ("", "reopened"), "closed": ("", "completed", "not_planned")}
            if state not in reasons or reason not in reasons[state]:
                raise ValueError("GitHub issue state and reason must specify a valid open or closed state")
        except ValueError as error:
            return self._invalid(requested, error)
        payload = {"state": state}
        if reason:
            payload["state_reason"] = reason
        response = await self._update(call, requested, "PATCH", path, payload)
        if isinstance(response, MutationAttempt):
            return response
        try:
            record = _record(_decode(response.body, dict))
            issue = _issue_fields(record, 0)
            if (
                issue.number != input.issue_number
                or record.get("state") != state
                or issue.updated_at == datetime.min.replace(tzinfo=UTC)
                or len(issue.node_id.encode()) > 128
            ):
                raise ValueError("GitHub returned a different or incomplete issue")
            result = UpdatedIssueState(
                number=issue.number,
                url=issue.url,
                state=state,
                state_reason=issue.state_reason,
                updated_at=issue.updated_at,
            )
            receipt = replace(response.receipt(), provider_object_id=issue.node_id)
            return MutationAttempt.branch_result("updated", result, receipt)
        except (ValueError, TypeError, OverflowError):
            return MutationAttempt.retry(
                _failure(self.operation_id, FailureKind.PROTOCOL, "GitHub returned an invalid issue")
            )


class ReplaceIssueLabelsOperation(_IssueUpdate):
    """Replace an issue's entire label set, including replacing it with an empty list."""

    operation_id = "replaceIssueLabels"

    def definition(self) -> Any:
        """Return the manifest's label replacement contract."""
        return definitions.REPLACE_ISSUE_LABELS_DEFINITION

    async def invoke(
        self, call: Call, input: ReplaceIssueLabelsInput
    ) -> MutationAttempt[ReplacedIssueLabels]:
        """Send the full set and return the labels GitHub confirmed."""
        requested = ReplacedIssueLabels(number=max(0, input.issue_number))
        try:
            path = _issue_path(input.owner, input.repository, input.issue_number)
            if len(input.labels) > 100:
                raise ValueError("GitHub issue has more than 100 labels")
            labels = [label.strip() for label in input.labels]
            if any(
                not 1 <= len(label) <= 50 or any(unicodedata.category(char) == "Cc" for char in label)
                for label in labels
            ):
                raise ValueError("GitHub issue labels must be one line of 1 through 50 characters")
        except ValueError as error:
            return self._invalid(requested, error)
        response = await self._update(call, requested, "PUT", path + "/labels", {"labels": labels})
        if isinstance(response, MutationAttempt):
            return response
        try:
            records = _decode(response.body, list)
            if len(records) > 100:
                raise ValueError("GitHub returned too many labels")
            result = ReplacedIssueLabels(
                number=input.issue_number,
                labels=_names(records, "name", 256),
                url=self._web_url(path.removeprefix("/repos")),
            )
            return MutationAttempt.branch_result("replaced", result, response.receipt())
        except (ValueError, TypeError, OverflowError):
            return MutationAttempt.retry(
                _failure(self.operation_id, FailureKind.PROTOCOL, "GitHub returned an invalid label list")
            )

    def _web_url(self, issue_path: str) -> str:
        endpoint = urlsplit(self.client._base_url)
        if endpoint.hostname == "api.github.com" and not endpoint.path.strip("/"):
            return f"{endpoint.scheme}://github.com{issue_path}"
        if endpoint.path.rstrip("/") == "/api/v3":
            return f"{endpoint.scheme}://{endpoint.netloc}{issue_path}"
        return ""
