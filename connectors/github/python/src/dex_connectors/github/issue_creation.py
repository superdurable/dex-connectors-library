# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Create GitHub issues and comments with a bounded, checkpointed POST and provider read-back."""

import hashlib
import re
import unicodedata
from abc import ABC, abstractmethod
from dataclasses import dataclass, field, replace
from datetime import UTC, datetime
from typing import Any, Generic, Literal, TypeVar

import httpx
from dex_connectors.sdk import (
    Call,
    CallID,
    Failure,
    FailureKind,
    IdempotencyKey,
    MutationAttempt,
    MutationDefinition,
    Receipt,
)
from dex_connectors.sdk.providerhttp import ProviderTransportError
from dex_connectors.sdk.singledispatch import (
    CheckpointError,
    DecisionKind,
    DispatchNotAllowedError,
    Fence,
    InsufficientAttemptTimeError,
    WriteWindowTimeoutError,
)

from ._generated.definitions import CREATE_ISSUE_COMMENT_DEFINITION, CREATE_ISSUE_DEFINITION
from .client import (
    _LOGIN,
    Client,
    Credentials,
    _access_token,
    _can_write_issues,
    _CredentialState,
    _decode,
    _failure,
    _Oversized,
    _Response,
)
from .issues import _issue_fields, _record
from .models import CreatedIssue, CreatedIssueComment, CreateIssueCommentInput, CreateIssueInput
from .operations import _integer, _page, _raw_string, _repository_coordinates, _time, _url

_Input = TypeVar("_Input", CreateIssueInput, CreateIssueCommentInput)
_Output = TypeVar("_Output", CreatedIssue, CreatedIssueComment)


@dataclass
class _Candidate(Generic[_Output]):
    value: _Output
    saved_number: int
    receipt_id: str
    author: str
    body: str
    is_pull_request: bool = False


@dataclass
class _ReadBack(Generic[_Output]):
    status: Literal["found", "missing", "unverifiable", "retry"]
    receipt: Receipt = field(default_factory=Receipt)
    candidate: _Candidate[_Output] | None = None
    failure: Failure | None = None
    delay: float = 0


class _CreationOperation(ABC, Generic[_Input, _Output]):
    contract: MutationDefinition
    is_comment: bool

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest contract and send budget."""
        return self.contract

    def idempotency_key(self, call_id: CallID, input: _Input) -> IdempotencyKey:
        """Use the stable Call ID for the receipt and derive the body marker separately."""
        return IdempotencyKey(call_id)

    async def invoke(self, call: Call, input: _Input) -> MutationAttempt[_Output]:
        """Validate input, recover any earlier send, and dispatch within the Step's send cap."""
        requested = self.requested(input)
        marker = "<!-- dex-connector-call: " + hashlib.sha256(call.id.encode()).hexdigest() + " -->"
        operation_id = self.contract.operation.operation_id
        try:
            path, payload = self.prepare(input, marker)
        except ValueError as error:
            return MutationAttempt.branch_result(
                "defect", requested, Receipt(), _failure(operation_id, FailureKind.VALIDATION, str(error))
            )
        try:
            fence = Fence(call, self.contract.step_defaults.execute_method_timeout, max_sends=call.max_sends)
        except ValueError:
            return MutationAttempt.branch_result(
                "defect",
                requested,
                Receipt(),
                _failure(operation_id, FailureKind.LOCAL_DEFECT, "Invalid dispatch context"),
            )
        decision = await fence.decide()
        if decision.kind == DecisionKind.FAIL_CLOSED:
            return MutationAttempt.retry(
                _failure(operation_id, FailureKind.AVAILABILITY, "Cannot read GitHub dispatch checkpoint")
            )
        earlier = decision.kind != DecisionKind.SEND_ALLOWED or decision.prior_send_upper_bound > 0
        credential, early = await self.client._credential(call, operation_id, requested)
        if early is not None and early.kind == "retry":
            if not earlier:
                try:
                    await fence.record_not_sent()
                except Exception:
                    return MutationAttempt.retry(
                        _failure(operation_id, FailureKind.AVAILABILITY, "Cannot save pre-send checkpoint")
                    )
            return MutationAttempt.retry(
                _failure(
                    operation_id, FailureKind.AUTHENTICATION, "GitHub credentials are temporarily unavailable"
                )
            )
        if credential is None or not _can_write_issues(credential.value.auth_method_id):
            kind = FailureKind.AUTHENTICATION if credential is None else FailureKind.AUTHORIZATION
            failure = _failure(operation_id, kind, "GitHub repository authorization is unavailable")
            if earlier:
                return MutationAttempt.uncertain(requested, failure, Receipt())
            try:
                await fence.record_not_sent()
            except Exception:
                # A terminal first-attempt refusal cannot have created a resource.
                pass
            return MutationAttempt.branch_result(
                "defect" if credential is None else "insufficientScope", requested, Receipt(), failure
            )
        write = _CreationAttempt(
            self, call, requested, credential, path, payload, marker, fence, decision.prior_send_upper_bound
        )
        if earlier:
            checkpoint = decision.marker
            saved = checkpoint.provider_id if checkpoint is not None and checkpoint.call_id == call.id else ""
            read_back = await write.find(saved)
            if read_back.candidate is not None:
                return write.confirmed(read_back.candidate, read_back.receipt, recovered=True)
            if read_back.failure is not None:
                return MutationAttempt.retry(read_back.failure, read_back.delay)
            if (
                saved
                or read_back.status == "unverifiable"
                or decision.kind == DecisionKind.READ_BACK_REQUIRED
            ):
                return MutationAttempt.uncertain(
                    requested,
                    _failure(
                        operation_id,
                        FailureKind.AVAILABILITY,
                        "Earlier GitHub creation could not be confirmed",
                    ),
                    read_back.receipt,
                )
        return await write.dispatch()

    @abstractmethod
    def requested(self, input: _Input) -> _Output:
        """Return the identifying fields carried on failure or uncertainty."""

    @abstractmethod
    def prepare(self, input: _Input, marker: str) -> tuple[str, dict[str, Any]]:
        """Validate the request and attach the Call ID marker."""

    @abstractmethod
    def candidate(self, item: dict[str, Any], requested: _Output) -> _Candidate[_Output] | None:
        """Decode a provider object and check its creation identity."""


def _marked_body(body: str, marker: str) -> str:
    try:
        body.encode("utf-8")
    except UnicodeEncodeError:
        raise ValueError("GitHub body must contain valid Unicode") from None
    if "\0" in body or len(body) + len(marker) + 2 > 65536:
        raise ValueError("GitHub body exceeds the length limit or contains a null character")
    return body + "\n\n" + marker if body.strip() else marker


def _single_line(value: str, maximum: int) -> bool:
    return 0 < len(value) <= maximum and all(unicodedata.category(char) not in ("Cc", "Cs") for char in value)


class CreateIssueOperation(_CreationOperation[CreateIssueInput, CreatedIssue]):
    """Create one repository issue and recover it by issue number or creator and body marker."""

    contract = CREATE_ISSUE_DEFINITION
    is_comment = False

    def requested(self, input: CreateIssueInput) -> CreatedIssue:
        """Retain the requested repository and title for reconciliation."""
        return CreatedIssue(
            owner=input.owner.strip(), repository=input.repository.strip(), title=input.title.strip()
        )

    def prepare(self, input: CreateIssueInput, marker: str) -> tuple[str, dict[str, Any]]:
        """Validate the repository, issue text, labels and assignee logins."""
        owner, repository = _repository_coordinates(input.owner, input.repository)
        title = input.title.strip()
        if not _single_line(title, 256):
            raise ValueError("GitHub issue requires a single-line title of at most 256 characters")
        payload: dict[str, Any] = {"title": title, "body": _marked_body(input.body, marker)}
        if input.labels:
            labels = [label.strip() for label in input.labels]
            if len(labels) > 100 or not all(_single_line(label, 50) for label in labels):
                raise ValueError("Invalid GitHub issue label list")
            payload["labels"] = labels
        if input.assignees:
            logins = [login.strip() for login in input.assignees]
            if len(logins) > 10 or not all(_LOGIN.fullmatch(login) for login in logins):
                raise ValueError("Invalid GitHub issue assignees")
            payload["assignees"] = logins
        return f"/repos/{owner}/{repository}/issues", payload

    def candidate(self, item: dict[str, Any], requested: CreatedIssue) -> _Candidate[CreatedIssue] | None:
        """Require a positive issue number, node ID, state and creation timestamp."""
        issue = _issue_fields(item, 0)
        if (
            issue.number <= 0
            or not issue.node_id
            or len(issue.node_id.encode()) > 128
            or not issue.state
            or issue.created_at == datetime.min.replace(tzinfo=UTC)
        ):
            return None
        result = replace(
            requested,
            number=issue.number,
            node_id=issue.node_id,
            id=max(0, _integer(item.get("id"))),
            title=issue.title,
            state=issue.state,
            url=issue.url,
            created_at=issue.created_at,
            labels=issue.labels,
            assignees=issue.assignees,
        )
        return _Candidate(
            result,
            issue.number,
            issue.node_id,
            _raw_string(_record(item.get("user")).get("login")),
            _raw_string(item.get("body")),
            item.get("pull_request") is not None,
        )


class CreateIssueCommentOperation(_CreationOperation[CreateIssueCommentInput, CreatedIssueComment]):
    """Add a comment to an existing issue and recover it by saved ID or an authored marker."""

    contract = CREATE_ISSUE_COMMENT_DEFINITION
    is_comment = True

    def requested(self, input: CreateIssueCommentInput) -> CreatedIssueComment:
        """Retain the issue number for reconciliation."""
        return CreatedIssueComment(issue_number=max(0, input.issue_number))

    def prepare(self, input: CreateIssueCommentInput, marker: str) -> tuple[str, dict[str, Any]]:
        """Require an existing issue number and nonblank comment body."""
        owner, repository = _repository_coordinates(input.owner, input.repository)
        if input.issue_number <= 0 or not input.body.strip():
            raise ValueError("A positive issue number and nonblank comment are required")
        return f"/repos/{owner}/{repository}/issues/{input.issue_number}/comments", {
            "body": _marked_body(input.body, marker)
        }

    def candidate(
        self, item: dict[str, Any], requested: CreatedIssueComment
    ) -> _Candidate[CreatedIssueComment] | None:
        """Require a positive comment ID and creation timestamp."""
        comment_id = _integer(item.get("id"))
        created = _time(item.get("created_at"))
        url = _url(item.get("html_url"))
        body = _raw_string(item.get("body"))
        author = _raw_string(_record(item.get("user")).get("login"))
        if comment_id <= 0 or created is None or created == datetime.min.replace(tzinfo=UTC):
            return None
        return _Candidate(
            replace(requested, comment_id=comment_id, url=url, created_at=created),
            comment_id,
            str(comment_id),
            author,
            body,
        )


class _CreationAttempt(Generic[_Input, _Output]):
    def __init__(
        self,
        operation: _CreationOperation[_Input, _Output],
        call: Call,
        requested: _Output,
        credential: _CredentialState,
        path: str,
        payload: dict[str, Any],
        marker: str,
        fence: Fence,
        prior_sends: int,
    ) -> None:
        self.operation: _CreationOperation[_Input, _Output] = operation
        self.client = operation.client
        self.call = call
        self.requested: _Output = requested
        self.credential = credential
        self.path = path
        self.payload = payload
        self.marker = marker
        self.fence = fence
        self.prior_sends = prior_sends

    def failure(self, kind: FailureKind, message: str) -> Failure:
        return _failure(self.operation.contract.operation.operation_id, kind, message)

    def confirmed(
        self, candidate: _Candidate[_Output], receipt: Receipt, *, recovered: bool
    ) -> MutationAttempt[_Output]:
        metadata = {"foundByReadBack": "true"} if recovered else receipt.metadata
        return MutationAttempt.branch_result(
            "created",
            candidate.value,
            replace(receipt, provider_object_id=candidate.receipt_id, metadata=metadata),
        )

    async def dispatch(self) -> MutationAttempt[_Output]:
        try:
            response = await self.fence.dispatch(self._post)
        except (CheckpointError, InsufficientAttemptTimeError):
            return MutationAttempt.retry(
                self.failure(
                    FailureKind.AVAILABILITY, "GitHub dispatch checkpoint or time budget unavailable"
                )
            )
        except DispatchNotAllowedError:
            failure = self.failure(FailureKind.LOCAL_DEFECT, "GitHub dispatch was not allowed")
            if self.prior_sends:
                return MutationAttempt.uncertain(self.requested, failure, Receipt())
            return MutationAttempt.branch_result("defect", self.requested, Receipt(), failure)
        except _Oversized as error:
            return await self._after_response(error.response, unusable=True)
        except (ProviderTransportError, WriteWindowTimeoutError) as error:
            if isinstance(error, ProviderTransportError) and error.provably_not_sent:
                return await self._unprocessed(
                    self.failure(FailureKind.TRANSPORT, "GitHub request did not leave the worker")
                )
            if isinstance(error, ProviderTransportError):
                status, headers = error.status_code, error.headers
            else:
                status, headers = error.observed_status, None
            if status is not None:
                response = _Response(httpx.Response(status, headers=headers), b"")
                return await self._after_response(response, unusable=True)
            return await self._reconcile(
                self.failure(FailureKind.TRANSPORT, "GitHub write outcome is unknown"), Receipt()
            )
        return await self._after_response(response, unusable=False)

    async def _post(self, deadline: datetime) -> _Response:
        return await self.client._send_once(self.credential, "POST", self.path, payload=self.payload)

    async def _after_response(self, response: _Response, *, unusable: bool) -> MutationAttempt[_Output]:
        receipt = response.receipt()
        if 200 <= response.status < 300:
            candidate = None
            if not unusable:
                try:
                    candidate = self.operation.candidate(
                        _record(_decode(response.body, dict)), self.requested
                    )
                except (ValueError, TypeError, OverflowError):
                    pass  # The POST succeeded, so read back before reporting an unusable result.
            if candidate is None:
                recovered = await self.find("")
                if recovered.candidate is not None:
                    return self.confirmed(recovered.candidate, recovered.receipt, recovered=True)
                return MutationAttempt.uncertain(
                    self.requested,
                    self.failure(
                        FailureKind.PROTOCOL,
                        "GitHub accepted the write but its result could not be confirmed",
                    ),
                    receipt,
                )
            try:
                await self.fence.record_provider_id(str(candidate.saved_number))
            except Exception:
                pass  # The provider response confirms creation even when the optional ID checkpoint fails.
            return self.confirmed(candidate, receipt, recovered=False)
        classified = self.client._classify(
            self.operation.contract.operation.operation_id, response, self.requested
        )
        assert classified is not None and classified.failure is not None
        if classified.failure.kind == FailureKind.RATE_LIMIT or response.status == 503:
            return await self._unprocessed(classified.failure, classified.retry_after_seconds)
        if not unusable and response.status in (400, 401, 403, 404, 411, 413, 414, 415, 422):
            if response.status == 401 and await self._has_replacement():
                return await self._unprocessed(
                    self.failure(FailureKind.AUTHENTICATION, "GitHub access token refreshed for retry")
                )
            failure = classified.failure
            if response.status in (400, 422):
                failure = self.failure(FailureKind.VALIDATION, "GitHub rejected the write")
            if self.prior_sends:
                return MutationAttempt.uncertain(self.requested, failure, receipt)
            try:
                await self.fence.record_can_resend()
            except Exception:
                return MutationAttempt.retry(
                    self.failure(FailureKind.AVAILABILITY, "Could not checkpoint GitHub refusal")
                )
            return MutationAttempt.branch_result(classified.branch, self.requested, receipt, failure)
        return await self._reconcile(
            self.failure(FailureKind.AVAILABILITY, "GitHub write outcome is unknown"), receipt
        )

    async def _has_replacement(self) -> bool:
        provider = self.client._credentials
        if not hasattr(provider, "resolve_after_rejection"):
            return False
        try:
            replacement = await provider.resolve_after_rejection(self.call)
        except Exception:
            return False
        return isinstance(replacement, Credentials) and bool(_access_token(replacement))

    async def _unprocessed(self, failure: Failure, delay: float = 0) -> MutationAttempt[_Output]:
        try:
            await self.fence.record_can_resend()
        except Exception:
            failure = self.failure(
                FailureKind.AVAILABILITY, "Could not checkpoint unprocessed GitHub request"
            )
        return MutationAttempt.retry(failure, delay)

    async def _reconcile(self, failure: Failure, receipt: Receipt) -> MutationAttempt[_Output]:
        recovered = await self.find("")
        if recovered.candidate is not None:
            return self.confirmed(recovered.candidate, recovered.receipt, recovered=True)
        if recovered.status == "retry" or self.prior_sends + 1 < self.call.max_sends:
            return MutationAttempt.retry(failure, recovered.delay)
        return MutationAttempt.uncertain(self.requested, failure, receipt)

    async def _read(self, path: str, query: dict[str, str] | None = None) -> _Response | _ReadBack[_Output]:
        try:
            response = await self.client._send(self.call, replace(self.credential), "GET", path, query)
        except _Oversized as error:
            return _ReadBack("unverifiable", error.response.receipt())
        except (ProviderTransportError, httpx.HTTPError, ValueError):
            return _ReadBack(
                "retry", failure=self.failure(FailureKind.TRANSPORT, "GitHub read-back transport unavailable")
            )
        classified = self.client._classify(
            self.operation.contract.operation.operation_id, response, self.requested
        )
        if classified is None:
            return response
        if classified.kind == "retry":
            return _ReadBack(
                "retry", response.receipt(), failure=classified.failure, delay=classified.retry_after_seconds
            )
        return _ReadBack("unverifiable", response.receipt())

    async def find(self, saved: str) -> _ReadBack[_Output]:
        if saved:
            digits = saved.removeprefix("+").lstrip("0")
            if not re.fullmatch(r"[0-9]{1,19}", digits) or int(digits) >= (1 << 63):
                return _ReadBack("unverifiable")
            base = self.path.rsplit("/", 2)[0] + "/comments" if self.operation.is_comment else self.path
            response = await self._read(f"{base}/{int(digits)}")
            if isinstance(response, _ReadBack):
                return response
            try:
                candidate = self.operation.candidate(_record(_decode(response.body, dict)), self.requested)
            except (ValueError, TypeError, OverflowError):
                candidate = None
            if candidate is not None and candidate.saved_number == int(digits):
                return _ReadBack("found", response.receipt(), candidate)
            return _ReadBack("unverifiable", response.receipt())
        response = await self._read("/user")
        if isinstance(response, _ReadBack):
            return response
        try:
            login = _raw_string(_record(_decode(response.body, dict)).get("login"))
        except (ValueError, TypeError):
            login = ""
        if not _LOGIN.fullmatch(login):
            return _ReadBack("unverifiable", response.receipt())
        page = 1
        for _ in range(5):
            query = {"per_page": "100" if self.operation.is_comment else "30", "page": str(page)}
            if not self.operation.is_comment:
                query.update(creator=login, state="all", sort="created", direction="desc")
            response = await self._read(self.path, query)
            if isinstance(response, _ReadBack):
                return response
            try:
                items = _decode(response.body, object)
                if items is None:
                    items = []
                if not isinstance(items, list):
                    raise ValueError("invalid GitHub resource list")
                candidates = [self.operation.candidate(_record(value), self.requested) for value in items]
                for candidate in candidates:
                    if (
                        candidate is not None
                        and not candidate.is_pull_request
                        # Go compares one rune at a time, so a multi-character fold cannot match.
                        and len(candidate.author) == len(login)
                        and candidate.author.casefold() == login.casefold()
                        and self.marker in candidate.body
                    ):
                        return _ReadBack("found", response.receipt(), candidate)
                if self.operation.is_comment:
                    page = _page(response, 0, "last") if page == 1 else page - 1
                    if page <= 1:
                        break
                elif _page(response, page):
                    page += 1
                else:
                    break
            except (ValueError, TypeError, OverflowError):
                return _ReadBack("unverifiable", response.receipt())
        return _ReadBack("missing", response.receipt())
