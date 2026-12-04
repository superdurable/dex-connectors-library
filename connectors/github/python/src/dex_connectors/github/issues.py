# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Read one repository issue page with the selected GitHub authorization method."""

import unicodedata
from datetime import UTC, datetime
from typing import Any

from dex_connectors.sdk import Call, FailureKind, QueryAttempt

from ._generated.definitions import LIST_ISSUES_DEFINITION
from .client import _LOGIN, _decode
from .models import Issue, IssuePage, ListIssuesInput
from .operations import (
    _integer,
    _page,
    _provider_time,
    _raw_string,
    _RepositoryPageOperation,
    _string,
    _time,
    _truncate,
    _url,
)


class ListIssuesOperation(_RepositoryPageOperation):
    """List issues in creation order and return the next page number."""

    operation_id = "listIssues"
    definition_value = LIST_ISSUES_DEFINITION
    success_branch = "listed"
    empty = IssuePage()

    async def invoke(self, call: Call, input: ListIssuesInput) -> QueryAttempt[IssuePage]:
        """Fetch a bounded page after validating all filters and the repository name."""
        owner, repository, size, page, early = self._validate(input)
        if early:
            return early
        maximum = input.max_body_characters or 4000
        try:
            query = _issue_query(input, size, page)
            if not 1 <= maximum <= 16384:
                raise ValueError("maxBodyCharacters must be between 1 and 16384")
        except ValueError as error:
            return self.client._branch(
                self.operation_id, "defect", self.empty, FailureKind.VALIDATION, str(error)
            )
        credential, early = await self._credential(call)
        if early:
            return early
        response, early = await self._repository_fetch(call, credential, owner, repository, "/issues", query)
        if early:
            return early
        assert response is not None
        try:
            records = _decode(response.body, list)
            if len(records) > size:
                raise ValueError("too many issues")
            issues = tuple(issue for item in records if (issue := _read_issue(item, maximum)) is not None)
            return self._success(IssuePage(issues, _page(response, page)), response)
        except (ValueError, TypeError, OverflowError):
            return self._invalid(response, "GitHub returned an invalid issue page")


def _issue_query(input: ListIssuesInput, size: int, page: int) -> dict[str, str]:
    state = input.state.strip() or "open"
    if state not in ("open", "closed", "all"):
        raise ValueError("issue state must be open, closed, or all")
    query = {"state": state, "sort": "created", "direction": "desc", "per_page": str(size), "page": str(page)}
    if len(input.labels) > 100:
        raise ValueError("issue label filter has more than 100 labels")
    labels = [label.strip() for label in input.labels]
    for label in labels:
        if (
            not label
            or len(label.encode()) > 256
            or "," in label
            or any(unicodedata.category(char) == "Cc" for char in label)
        ):
            raise ValueError("issue label filter names must be one line without commas")
    if labels:
        query["labels"] = ",".join(labels)
    creator = input.creator.strip()
    if creator:
        if not _LOGIN.fullmatch(creator):
            raise ValueError("issue creator login is invalid")
        query["creator"] = creator
    if input.updated_since is not None:
        if input.updated_since == datetime.min.replace(tzinfo=UTC):
            raise ValueError("issue updatedSince must be a time")
        query["since"] = _provider_time(input.updated_since)
    return query


def _record(value: Any) -> dict[str, Any]:
    if value is None:
        return {}
    if not isinstance(value, dict):
        raise ValueError("expected a GitHub response object")
    return {key.lower(): member for key, member in value.items()}


def _names(value: Any, field: str, limit: int) -> tuple[str, ...]:
    if value is None:
        return ()
    if not isinstance(value, list):
        raise ValueError("expected a GitHub response array")
    result = []
    for index, record in enumerate(value):
        name = _string(_record(record).get(field), limit)
        if index < 100 and name:
            result.append(name)
    return tuple(result)


def _read_issue(value: Any, maximum: int) -> Issue | None:
    item = _record(value)
    issue = _issue_fields(item, maximum)
    if item.get("pull_request") is not None:
        return None
    if (
        issue.number <= 0
        or not issue.state
        or len(issue.node_id.encode()) > 128
        or item.get("created_at") is None
        or item.get("updated_at") is None
    ):
        raise ValueError("invalid GitHub issue")
    return issue


def _issue_fields(item: dict[str, Any], maximum: int) -> Issue:
    _integer(item.get("id"))
    number = _integer(item.get("number"))
    node_id = _raw_string(item.get("node_id"))
    state = _string(item.get("state"), 32)
    title = _string(item.get("title"), 1024)
    body, truncated = _truncate(item.get("body"), maximum)
    state_reason = _string(item.get("state_reason"), 32)
    url = _url(item.get("html_url"))
    author = _string(_record(item.get("user")).get("login"), 100)
    labels = _names(item.get("labels"), "name", 256)
    assignees = _names(item.get("assignees"), "login", 100)
    comments = _integer(item.get("comments"))
    created, updated, closed = (_time(item.get(key)) for key in ("created_at", "updated_at", "closed_at"))
    if item.get("pull_request") is not None:
        _record(item["pull_request"])
    return Issue(
        number=number,
        node_id=node_id,
        title=title,
        body=body,
        body_truncated=truncated,
        state=state,
        state_reason=state_reason,
        url=url,
        author_login=author,
        labels=labels,
        assignees=assignees,
        comments=max(comments, 0),
        created_at=created or datetime.min.replace(tzinfo=UTC),
        updated_at=updated or datetime.min.replace(tzinfo=UTC),
        closed_at=closed,
    )
