# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Jotform operations with Go-compatible provider decisions."""

import json
import re
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from functools import partial
from typing import Any, TypeVar
from urllib.parse import urlencode

import httpx
from dex_connectors.sdk import (
    Call,
    CallID,
    CredentialProvider,
    Failure,
    FailureKind,
    IdempotencyKey,
    MutationAttempt,
    MutationDefinition,
    QueryAttempt,
    QueryDefinition,
    ReauthorizationRequiredError,
    Receipt,
)
from dex_connectors.sdk.providerhttp import (
    BodyTooLargeError,
    ProviderTransportError,
    is_header_safe_credential,
    new_provider_http_client,
    parse_retry_after,
    read_bounded_body,
    send_traced,
    validate_base_url,
)
from dex_connectors.sdk.singledispatch import (
    CheckpointError,
    DecisionKind,
    DispatchNotAllowedError,
    Fence,
    InsufficientAttemptTimeError,
    WriteWindowTimeoutError,
)

from ._generated.config import Config as Config
from ._generated.config import Credentials as Credentials
from ._generated.definitions import (
    CREATE_FORM_DEFINITION,
    CREATE_SUBMISSION_DEFINITION,
    DELETE_FORM_DEFINITION,
    DELETE_SUBMISSION_DEFINITION,
    GET_FORM_DEFINITION,
    GET_SUBMISSION_DEFINITION,
    LIST_FORM_SUBMISSIONS_DEFINITION,
    LIST_FORMS_DEFINITION,
    UPDATE_FORM_TITLE_DEFINITION,
    UPDATE_SUBMISSION_DEFINITION,
)
from .models import (
    CreateFormInput,
    CreateSubmissionInput,
    FormMetadata,
    FormsPage,
    GetFormInput,
    GetSubmissionInput,
    ListFormsInput,
    ListFormSubmissionsInput,
    SubmissionMetadata,
    SubmissionsPage,
    UpdateFormTitleInput,
    UpdateSubmissionInput,
    WriteResult,
)

Output = TypeVar("Output")
_NUMERIC_ID = re.compile(r"[0-9]{1,24}\Z")


@dataclass(frozen=True, slots=True)
class _Outcome:
    """A classified provider branch or retry."""

    branch: str
    failure: Failure
    is_retry: bool = False
    retry_after_seconds: float = 0

    def with_empty(self, empty: Output) -> QueryAttempt[Output]:
        """Apply this decision to the operation's empty output."""
        if self.is_retry:
            return QueryAttempt.retry(self.failure, self.retry_after_seconds)
        return QueryAttempt.branch_result(self.branch, empty, Receipt(), self.failure)


def _failure(operation: str, branch: str, kind: FailureKind, message: str) -> _Outcome:
    return _Outcome(branch, Failure(kind, "jotform", operation, message))


def _invalid(operation: str, empty: Output) -> QueryAttempt[Output]:
    return _failure(
        operation, "invalidResponse", FailureKind.PROTOCOL, "Jotform returned invalid JSON"
    ).with_empty(empty)


def _numeric_id(value: object) -> bool:
    return isinstance(value, str) and _NUMERIC_ID.fullmatch(value) is not None


class Client:
    """Resolve Jotform credentials per call and bound each API response."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None or credentials is None:
            raise ValueError("Jotform configuration and credentials are required")
        if type(config.max_response_bytes) is not int or config.max_response_bytes < 1:
            raise ValueError("Jotform response limit must be positive")
        if config.timeout_seconds <= 0:
            raise ValueError("Jotform timeout must be positive")
        self.base_url = validate_base_url(config.base_url).rstrip("/")
        self.max_response_bytes = config.max_response_bytes
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(config.timeout_seconds)
        self._owns_client = http_client is None

    def list_forms(self) -> "ListFormsOperation":
        """Bind the form-list Query."""
        return ListFormsOperation(self)

    def get_submission(self) -> "GetSubmissionOperation":
        """Bind the submission metadata Query."""
        return GetSubmissionOperation(self)

    def get_form(self) -> "GetFormOperation":
        """Read Jotform form identity, title, and status."""
        return GetFormOperation(self)

    def list_form_submissions(self) -> "ListFormSubmissionsOperation":
        """List one page of Jotform submission metadata."""
        return ListFormSubmissionsOperation(self)

    def create_form(self) -> "CreateFormOperation":
        """Create a titled Jotform form with the default questions."""
        return CreateFormOperation(self)

    def update_form_title(self) -> "UpdateFormTitleOperation":
        """Replace the title of a Jotform form."""
        return UpdateFormTitleOperation(self)

    def delete_form(self) -> "DeleteFormOperation":
        """Delete a Jotform form by ID."""
        return DeleteFormOperation(self)

    def create_submission(self) -> "CreateSubmissionOperation":
        """Submit answers to a Jotform form."""
        return CreateSubmissionOperation(self)

    def update_submission(self) -> "UpdateSubmissionOperation":
        """Replace selected answers on a Jotform submission."""
        return UpdateSubmissionOperation(self)

    def delete_submission(self) -> "DeleteSubmissionOperation":
        """Delete a Jotform submission by ID."""
        return DeleteSubmissionOperation(self)

    async def aclose(self) -> None:
        """Close the transport when this client created it."""
        if self._owns_client:
            await self.http_client.aclose()

    async def get(self, call: Call, operation: str, path: str, has_not_found: bool) -> Any:
        """Fetch JSON or classify a provider failure without retaining its body."""
        document = await self._get_document(call, operation, path, has_not_found)
        if isinstance(document, _Outcome):
            return document
        return document[0]

    async def _get_document(
        self, call: Call, operation: str, path: str, has_not_found: bool
    ) -> tuple[object, float] | _Outcome:
        response = await self._request(call, "GET", path)
        if response.error == "credential":
            return _failure(
                operation,
                "defect",
                FailureKind.AUTHENTICATION,
                "connection credentials are unavailable or invalid",
            )
        if response.error == "request":
            return _Outcome(
                "", _operation_failure(operation, FailureKind.TRANSPORT, "Jotform request failed"), True
            )
        transient = _transient_status(response.status)
        if transient:
            return _Outcome("", _operation_failure(operation, *transient), True, response.retry_after)
        if response.status == 404 and has_not_found:
            return _failure(operation, "notFound", FailureKind.NOT_FOUND, "Jotform did not find the resource")
        if response.status != 200:
            return _failure(
                operation,
                "providerRejected",
                FailureKind.PROVIDER_REJECTION,
                f"Jotform rejected HTTP {response.status}",
            )
        if response.error == "too_large":
            return _failure(
                operation,
                "invalidResponse",
                FailureKind.RESPONSE_TOO_LARGE,
                "Jotform response exceeded the configured limit",
            )
        if response.error:
            return _Outcome(
                "",
                _operation_failure(operation, FailureKind.TRANSPORT, "Jotform response was interrupted"),
                True,
            )
        try:
            return json.loads(response.body), response.retry_after
        except ValueError:
            return _failure(
                operation, "invalidResponse", FailureKind.PROTOCOL, "Jotform returned invalid JSON"
            )

    async def _request(
        self,
        call: Call,
        method: str,
        path: str,
        payload: bytes | None = None,
        content_type: str = "",
        deadline: datetime | None = None,
    ) -> "_Response":
        try:
            credential = await self.credentials.resolve(call)
            api_key = credential.api_key.reveal()
        except (ValueError, LookupError, OSError, AttributeError, ReauthorizationRequiredError):
            return _Response(error="credential")
        if not is_header_safe_credential(api_key):
            return _Response(error="credential")
        headers = {"Accept": "application/json", "APIKEY": api_key}
        if payload is not None:
            headers["Content-Type"] = content_type
        try:
            request = self.http_client.build_request(
                method, self.base_url + path, headers=headers, content=payload
            )
            response, _ = await send_traced(self.http_client, request)
        except (ProviderTransportError, httpx.HTTPError, ValueError):
            return _Response(error="request")
        try:
            retry_after = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
            try:
                body = await read_bounded_body(response, self.max_response_bytes)
            except BodyTooLargeError:
                return _Response(response.status_code, b"", retry_after, "too_large")
            except ProviderTransportError:
                return _Response(response.status_code, b"", retry_after, "interrupted")
            return _Response(response.status_code, body, retry_after)
        finally:
            await response.aclose()


def _provider_code(
    operation: str, data: dict[str, Any], empty: Output, has_not_found: bool
) -> QueryAttempt[Output] | None:
    code = data.get("responseCode")
    if code is not None and type(code) is not int:
        return _invalid(operation, empty)
    if code == 200:
        return None
    if code == 429 or (isinstance(code, int) and code >= 500):
        return QueryAttempt.retry(
            Failure(
                FailureKind.AVAILABILITY, "jotform", operation, "Jotform reported temporary unavailability"
            )
        )
    if code == 404 and has_not_found:
        return _failure(
            operation, "notFound", FailureKind.NOT_FOUND, "Jotform did not find the submission"
        ).with_empty(empty)
    return _failure(
        operation, "providerRejected", FailureKind.PROVIDER_REJECTION, "Jotform rejected the request"
    ).with_empty(empty)


class ListFormsOperation:
    """List form IDs, titles, and statuses without questions or answers."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated form-list contract."""
        return LIST_FORMS_DEFINITION

    async def invoke(self, call: Call, input: ListFormsInput) -> QueryAttempt[FormsPage]:
        """Read one form page or select a Go-compatible optional branch."""
        empty = FormsPage()
        if (
            not isinstance(input, ListFormsInput)
            or type(input.offset) is not int
            or type(input.limit) is not int
            or input.offset < 0
            or not 0 <= input.limit <= 100
        ):
            return _failure(
                "listForms", "defect", FailureKind.VALIDATION, "offset or limit is invalid"
            ).with_empty(empty)
        limit = input.limit or 20
        response = await self.client.get(
            call, "listForms", "/user/forms?" + urlencode({"offset": input.offset, "limit": limit}), False
        )
        if isinstance(response, _Outcome):
            return response.with_empty(empty)
        if not isinstance(response, dict):
            return _invalid("listForms", empty)
        code_result = _provider_code("listForms", response, empty, False)
        if code_result is not None:
            return code_result
        records = response.get("content")
        if not isinstance(records, list):
            return _invalid("listForms", empty)
        forms = []
        for item in records:
            if (
                not isinstance(item, dict)
                or not _numeric_id(item.get("id"))
                or not isinstance(item.get("title"), str)
                or not item["title"]
            ):
                return _invalid("listForms", empty)
            status = item.get("status") or ""
            if not isinstance(status, str):
                return _invalid("listForms", empty)
            forms.append(FormMetadata(item["id"], item["title"], status))
        return QueryAttempt.branch_result("listed", FormsPage(tuple(forms), input.offset, limit), Receipt())


class GetSubmissionOperation:
    """Read one submission's identity and status without answers."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated submission contract."""
        return GET_SUBMISSION_DEFINITION

    async def invoke(self, call: Call, input: GetSubmissionInput) -> QueryAttempt[SubmissionMetadata]:
        """Read one submission or select a Go-compatible optional branch."""
        empty = SubmissionMetadata()
        if not isinstance(input, GetSubmissionInput) or not _numeric_id(input.submission_id):
            return _failure(
                "getSubmission", "defect", FailureKind.VALIDATION, "submission ID must be numeric"
            ).with_empty(empty)
        response = await self.client.get(call, "getSubmission", "/submission/" + input.submission_id, True)
        if isinstance(response, _Outcome):
            return response.with_empty(empty)
        if not isinstance(response, dict):
            return _invalid("getSubmission", empty)
        code_result = _provider_code("getSubmission", response, empty, True)
        if code_result is not None:
            return code_result
        content = response.get("content")
        if (
            not isinstance(content, dict)
            or not _numeric_id(content.get("id"))
            or not _numeric_id(content.get("form_id"))
            or not isinstance(content.get("created_at"), str)
            or not content["created_at"]
        ):
            return _invalid("getSubmission", empty)
        status = content.get("status") or ""
        if not isinstance(status, str):
            return _invalid("getSubmission", empty)
        output = SubmissionMetadata(content["id"], content["form_id"], status, content["created_at"])
        return QueryAttempt.branch_result("found", output, Receipt())


class GetFormOperation:
    """Read Jotform form identity, title, and status."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated Query contract."""
        return GET_FORM_DEFINITION

    async def invoke(self, call: Call, input: GetFormInput) -> QueryAttempt[FormMetadata]:
        """Validate input and classify the provider response."""
        operation = "getForm"
        if not _numeric_id(input.form_id):
            return _failure(
                operation, "defect", FailureKind.VALIDATION, "form ID must be numeric"
            ).with_empty(FormMetadata())
        return await _read(
            self.client, call, operation, f"/form/{input.form_id}", "found", FormMetadata(), _decode_form
        )


class ListFormSubmissionsOperation:
    """List one page of Jotform submission metadata."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated Query contract."""
        return LIST_FORM_SUBMISSIONS_DEFINITION

    async def invoke(self, call: Call, input: ListFormSubmissionsInput) -> QueryAttempt[SubmissionsPage]:
        """Validate input and classify the provider response."""
        operation = "listFormSubmissions"
        if (
            not _numeric_id(input.form_id)
            or type(input.limit) is not int
            or not 0 <= input.limit <= 100
            or type(input.offset) is not int
            or not 0 <= input.offset < 1 << 63
        ):
            return _failure(
                operation, "defect", FailureKind.VALIDATION, "form ID, offset, or limit is invalid"
            ).with_empty(SubmissionsPage())
        limit = input.limit or 20
        path = f"/form/{input.form_id}/submissions?limit={limit}&offset={input.offset}"
        return await _read(
            self.client,
            call,
            operation,
            path,
            "listed",
            SubmissionsPage(),
            partial(_decode_submission_page, input.form_id, input.offset, limit),
        )


class CreateFormOperation:
    """Create a titled Jotform form with the default questions."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated Mutation contract."""
        return CREATE_FORM_DEFINITION

    def idempotency_key(self, call_id: CallID, input: CreateFormInput) -> IdempotencyKey:
        """Preserve one call identity across retries."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: CreateFormInput) -> MutationAttempt[WriteResult]:
        """Validate input and classify the provider response."""
        operation = "createForm"
        if not _valid_title(input.title):
            return _write_branch(
                operation, "defect", FailureKind.VALIDATION, "bounded form title is required"
            )
        payload = json.dumps(
            {
                "properties": {"title": input.title},
                "questions": [
                    {"type": "control_head", "text": input.title, "order": "1", "name": "Header"},
                    {
                        "type": "control_textbox",
                        "text": "Answer",
                        "order": "2",
                        "name": "answer",
                        "validation": "None",
                        "required": "No",
                        "readonly": "No",
                        "size": "20",
                        "labelAlign": "Auto",
                        "hint": "",
                    },
                ],
            },
            ensure_ascii=False,
            separators=(",", ":"),
        ).encode()
        return await _limited_create(
            self.client, call, operation, "PUT", "/user/forms", payload, "application/json", self.definition()
        )


class UpdateFormTitleOperation:
    """Replace the title of a Jotform form."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated Mutation contract."""
        return UPDATE_FORM_TITLE_DEFINITION

    def idempotency_key(self, call_id: CallID, input: UpdateFormTitleInput) -> IdempotencyKey:
        """Preserve one call identity across retries."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: UpdateFormTitleInput) -> MutationAttempt[WriteResult]:
        """Validate input and classify the provider response."""
        operation = "updateFormTitle"
        if not _numeric_id(input.form_id) or not _valid_title(input.title):
            return _write_branch(
                operation, "defect", FailureKind.VALIDATION, "numeric form ID and bounded title are required"
            )
        payload = urlencode({"properties[title]": input.title}).encode()
        response = await self.client._request(
            call, "POST", f"/form/{input.form_id}/properties", payload, _FORM_TYPE
        )
        return _safe_write(operation, response, "updated", input.form_id)


class DeleteFormOperation:
    """Delete a Jotform form by ID."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated Mutation contract."""
        return DELETE_FORM_DEFINITION

    def idempotency_key(self, call_id: CallID, input: GetFormInput) -> IdempotencyKey:
        """Preserve one call identity across retries."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: GetFormInput) -> MutationAttempt[WriteResult]:
        """Validate input and classify the provider response."""
        operation = "deleteForm"
        if not _numeric_id(input.form_id):
            return _write_branch(operation, "defect", FailureKind.VALIDATION, "numeric form ID is required")
        response = await self.client._request(call, "DELETE", f"/form/{input.form_id}")
        return _safe_write(operation, response, "deleted", input.form_id)


class CreateSubmissionOperation:
    """Submit answers to a Jotform form."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated Mutation contract."""
        return CREATE_SUBMISSION_DEFINITION

    def idempotency_key(self, call_id: CallID, input: CreateSubmissionInput) -> IdempotencyKey:
        """Preserve one call identity across retries."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: CreateSubmissionInput) -> MutationAttempt[WriteResult]:
        """Validate input and classify the provider response."""
        operation = "createSubmission"
        if not _numeric_id(input.form_id):
            return _write_branch(operation, "defect", FailureKind.VALIDATION, "numeric form ID is required")
        payload = _encode_answers(input.answers)
        if payload is None:
            return _write_branch(
                operation,
                "defect",
                FailureKind.VALIDATION,
                "numeric question IDs and bounded non-empty answers are required",
            )
        return await _limited_create(
            self.client,
            call,
            operation,
            "POST",
            f"/form/{input.form_id}/submissions",
            payload,
            _FORM_TYPE,
            self.definition(),
        )


class UpdateSubmissionOperation:
    """Replace selected answers on a Jotform submission."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated Mutation contract."""
        return UPDATE_SUBMISSION_DEFINITION

    def idempotency_key(self, call_id: CallID, input: UpdateSubmissionInput) -> IdempotencyKey:
        """Preserve one call identity across retries."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: UpdateSubmissionInput) -> MutationAttempt[WriteResult]:
        """Validate input and classify the provider response."""
        operation = "updateSubmission"
        if not _numeric_id(input.submission_id):
            return _write_branch(
                operation, "defect", FailureKind.VALIDATION, "numeric submission ID is required"
            )
        payload = _encode_answers(input.answers)
        if payload is None:
            return _write_branch(
                operation,
                "defect",
                FailureKind.VALIDATION,
                "numeric question IDs and bounded non-empty answers are required",
            )
        response = await self.client._request(
            call, "POST", f"/submission/{input.submission_id}", payload, _FORM_TYPE
        )
        return _safe_write(operation, response, "updated", input.submission_id)


class DeleteSubmissionOperation:
    """Delete a Jotform submission by ID."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated Mutation contract."""
        return DELETE_SUBMISSION_DEFINITION

    def idempotency_key(self, call_id: CallID, input: GetSubmissionInput) -> IdempotencyKey:
        """Preserve one call identity across retries."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: GetSubmissionInput) -> MutationAttempt[WriteResult]:
        """Validate input and classify the provider response."""
        operation = "deleteSubmission"
        if not _numeric_id(input.submission_id):
            return _write_branch(
                operation, "defect", FailureKind.VALIDATION, "numeric submission ID is required"
            )
        response = await self.client._request(call, "DELETE", f"/submission/{input.submission_id}")
        return _safe_write(operation, response, "deleted", input.submission_id)


@dataclass(frozen=True, slots=True)
class _Response:
    status: int = 0
    body: bytes = b""
    retry_after: float = 0
    error: str = ""


_FORM_TYPE = "application/x-www-form-urlencoded"
_REFUSAL_STATUSES = frozenset({400, 401, 403, 404, 411, 413, 414, 415, 422})


def _reject_json_constant(value: str) -> None:
    raise ValueError("invalid JSON constant")


_DECODER = json.JSONDecoder(parse_constant=_reject_json_constant)


async def _read(
    client: Client,
    call: Call,
    operation: str,
    path: str,
    success: str,
    empty: Output,
    decode: Callable[[object, bool], Output],
) -> QueryAttempt[Output]:
    response = await client._get_document(call, operation, path, True)
    if isinstance(response, _Outcome):
        return response.with_empty(empty)
    body, delay = response
    try:
        document = _object(body)
        code = _response_code(document)
        value = decode(_field(document, "content"), code == 200)
    except ValueError:
        return _invalid(operation, empty)
    if code == 429 or code >= 500:
        return QueryAttempt.retry(
            _operation_failure(
                operation, FailureKind.AVAILABILITY, "Jotform reported temporary unavailability"
            ),
            delay,
        )
    if code == 404:
        return _failure(
            operation, "notFound", FailureKind.NOT_FOUND, "Jotform did not find the resource"
        ).with_empty(empty)
    if code != 200:
        return _failure(
            operation, "providerRejected", FailureKind.PROVIDER_REJECTION, "Jotform rejected the request"
        ).with_empty(empty)
    return QueryAttempt.branch_result(success, value, Receipt())


def _safe_write(
    operation: str, response: _Response, success: str, identifier: str
) -> MutationAttempt[WriteResult]:
    if response.error == "credential":
        return _write_branch(
            operation, "defect", FailureKind.AUTHENTICATION, "Jotform credentials are unavailable or invalid"
        )
    if response.error in ("request", "interrupted"):
        return _write_retry(operation, FailureKind.TRANSPORT, "Jotform request or response was interrupted")
    transient = _transient_status(response.status)
    if transient:
        return _write_retry(operation, *transient, response.retry_after)
    if response.status != 200:
        if _definite_refusal(response.status, response.body):
            return _rejected_write(operation, response.status)
        return _write_retry(
            operation, FailureKind.TRANSPORT, "Jotform write outcome is unknown", response.retry_after
        )
    if response.error == "too_large":
        return _write_retry(
            operation, FailureKind.RESPONSE_TOO_LARGE, "Jotform write response exceeded the configured limit"
        )
    try:
        code = _response_code(_object(json.loads(response.body)))
        if not code:
            raise ValueError
    except ValueError:
        return _write_retry(
            operation, FailureKind.PROTOCOL, "Jotform write response did not confirm the result"
        )
    if code == 429 or code >= 500:
        return _write_retry(
            operation,
            FailureKind.AVAILABILITY,
            "Jotform reported temporary unavailability",
            response.retry_after,
        )
    if code != 200:
        if _definite_refusal(code, response.body):
            return _rejected_write(operation, code)
        return _write_retry(operation, FailureKind.PROTOCOL, "Jotform write response was contradictory")
    return MutationAttempt.branch_result(success, WriteResult(identifier, True), Receipt())


async def _limited_create(
    client: Client,
    call: Call,
    operation: str,
    method: str,
    path: str,
    payload: bytes,
    content_type: str,
    definition: MutationDefinition,
) -> MutationAttempt[WriteResult]:
    try:
        fence = Fence(call, definition.step_defaults.execute_method_timeout, max_sends=call.max_sends)
    except ValueError:
        return _write_branch(
            operation, "defect", FailureKind.LOCAL_DEFECT, "Jotform dispatch fence could not be constructed"
        )
    decision = await fence.decide()
    prior = decision.prior_send_upper_bound
    if decision.kind == DecisionKind.FAIL_CLOSED:
        return _write_retry(operation, FailureKind.TRANSPORT, "an earlier Jotform create may have succeeded")
    if decision.kind == DecisionKind.READ_BACK_REQUIRED:
        return _uncertain(operation, FailureKind.TRANSPORT, "an earlier Jotform create may have succeeded")
    final_send = prior + 1 >= call.max_sends
    try:
        response = await fence.dispatch(partial(client._request, call, method, path, payload, content_type))
    except (CheckpointError, DispatchNotAllowedError, InsufficientAttemptTimeError):
        return _write_retry(operation, FailureKind.AVAILABILITY, "Jotform dispatch could not start safely")
    except WriteWindowTimeoutError:
        return _unknown_create(
            operation, final_send, FailureKind.TRANSPORT, "Jotform create outcome is unknown"
        )
    if response.error == "credential":
        if prior:
            return _uncertain(
                operation,
                FailureKind.AUTHENTICATION,
                "an earlier Jotform create may have succeeded, but credentials are unavailable",
            )
        return _write_branch(
            operation, "defect", FailureKind.AUTHENTICATION, "Jotform credentials are unavailable or invalid"
        )
    if response.status in (429, 503):
        try:
            await fence.record_can_resend()
        except CheckpointError:
            return _write_retry(
                operation, FailureKind.AVAILABILITY, "Jotform retry checkpoint could not be recorded"
            )
        kind = FailureKind.RATE_LIMIT if response.status == 429 else FailureKind.AVAILABILITY
        return _write_retry(operation, kind, "Jotform did not process the create", response.retry_after)
    if response.status != 200:
        if not _definite_refusal(response.status, response.body):
            return _unknown_create(
                operation,
                final_send,
                FailureKind.TRANSPORT,
                "Jotform create outcome is unknown",
                response.retry_after,
            )
        if prior:
            return _uncertain(
                operation, FailureKind.PROVIDER_REJECTION, "an earlier Jotform create may have succeeded"
            )
        try:
            await fence.record_can_resend()
        except CheckpointError:
            return _write_retry(operation, FailureKind.AVAILABILITY, "Jotform rejection checkpoint failed")
        return _write_branch(
            operation, "providerRejected", FailureKind.PROVIDER_REJECTION, "Jotform rejected the create"
        )
    try:
        document = _object(json.loads(response.body))
        code = _response_code(document)
        identifier = _text(_field(_object(_field(document, "content")), "id"))
        if not code:
            raise ValueError
    except ValueError:
        return _unknown_create(
            operation,
            final_send,
            FailureKind.PROTOCOL,
            "Jotform create response cannot be confirmed",
            response.retry_after,
        )
    if code == 429 or code >= 500:
        return _unknown_create(
            operation,
            final_send,
            FailureKind.AVAILABILITY,
            "Jotform reported an unknown create outcome",
            response.retry_after,
        )
    if code != 200 or not _numeric_id(identifier):
        return _unknown_create(
            operation,
            final_send,
            FailureKind.PROTOCOL,
            "Jotform create response lacked confirmation",
            response.retry_after,
        )
    return MutationAttempt.branch_result("created", WriteResult(identifier, True), Receipt())


def _unknown_create(
    operation: str, final_send: bool, kind: FailureKind, message: str, delay: float = 0
) -> MutationAttempt[WriteResult]:
    if final_send:
        return _uncertain(operation, kind, message)
    return _write_retry(operation, kind, message, delay)


def _uncertain(operation: str, kind: FailureKind, message: str) -> MutationAttempt[WriteResult]:
    return MutationAttempt.uncertain(WriteResult(), _operation_failure(operation, kind, message), Receipt())


def _definite_refusal(status: int, body: bytes) -> bool:
    if status not in _REFUSAL_STATUSES:
        return False
    try:
        source = body.decode().strip(" \t\r\n")
        document = _DECODER.decode(source)
        if not isinstance(document, dict) or not document:
            return False
    except ValueError:
        return False
    if document.get("success") is True or document.get("accepted") is True:
        return False
    fields = _raw_fields(source)
    if any(fields.get(key, "") not in ("", "null", "{}") for key in ("id", "content", "data")):
        return False
    return any(
        fields.get(key, "") not in ("", "null", '""', "[]", "{}") for key in ("error", "errors", "message")
    )


def _raw_fields(source: str) -> dict[str, str]:
    """Keep raw values because refusal checks require exact empty containers."""
    fields: dict[str, str] = {}
    cursor = 1
    while True:
        key_start = _skip_whitespace(source, cursor)
        if source[key_start] == "}":
            return fields
        key, key_end = _DECODER.raw_decode(source, key_start)
        value_start = _skip_whitespace(source, _skip_whitespace(source, key_end) + 1)
        _, value_end = _DECODER.raw_decode(source, value_start)
        fields[key] = source[value_start:value_end]
        separator = _skip_whitespace(source, value_end)
        if source[separator] == "}":
            return fields
        cursor = separator + 1


def _skip_whitespace(source: str, cursor: int) -> int:
    while cursor < len(source) and source[cursor] in " \t\r\n":
        cursor += 1
    return cursor


def _response_code(document: dict[str, object]) -> int:
    code = _field(document, "responsecode")
    if code is None:
        return 0
    if type(code) is not int or not -(1 << 63) <= code < 1 << 63:
        raise ValueError
    return code


def _object(value: object) -> dict[str, object]:
    if value is None:
        return {}
    if not isinstance(value, dict):
        raise ValueError
    return value


def _field(document: dict[str, object], name: str) -> object:
    return next((value for key, value in reversed(document.items()) if key.casefold() == name), None)


def _text(value: object) -> str:
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValueError
    return value


def _decode_form(content: object, require_identity: bool) -> FormMetadata:
    document = _object(content)
    identifier, title, status = (_text(_field(document, name)) for name in ("id", "title", "status"))
    if require_identity and (not _numeric_id(identifier) or not title):
        raise ValueError
    return FormMetadata(identifier, title, status)


def _decode_submission_page(
    form_id: str, offset: int, limit: int, content: object, require_identity: bool
) -> SubmissionsPage:
    if content is None and not require_identity:
        return SubmissionsPage()
    if not isinstance(content, list):
        raise ValueError
    submissions = []
    for value in content:
        document = _object(value)
        identifier, selected_form, status, created_at = (
            _text(_field(document, name)) for name in ("id", "form_id", "status", "created_at")
        )
        if require_identity and (not _numeric_id(identifier) or selected_form != form_id or not created_at):
            raise ValueError
        submissions.append(SubmissionMetadata(identifier, selected_form, status, created_at))
    return SubmissionsPage(tuple(submissions), offset, limit)


def _encode_answers(answers: dict[str, str] | None) -> bytes | None:
    if not answers:
        return None
    try:
        if any(not _numeric_id(key) or len(value.encode()) > 8192 for key, value in answers.items()):
            return None
        fields = [(f"submission[{key}]", value) for key, value in answers.items()]
        encoded = urlencode(sorted(fields)).encode()
    except UnicodeEncodeError:
        return None
    return encoded if len(encoded) <= 65536 else None


def _valid_title(title: str) -> bool:
    try:
        return bool(title.strip()) and len(title.encode()) <= 256
    except UnicodeEncodeError:
        return False


def _transient_status(status: int) -> tuple[FailureKind, str] | None:
    if status == 429:
        return FailureKind.RATE_LIMIT, "Jotform rate limited the request"
    if status == 408 or status >= 500:
        return FailureKind.AVAILABILITY, "Jotform is temporarily unavailable"
    return None


def _rejected_write(operation: str, status: int) -> MutationAttempt[WriteResult]:
    if status == 404:
        return _write_branch(
            operation, "notFound", FailureKind.NOT_FOUND, "Jotform did not find the resource"
        )
    return _write_branch(
        operation, "providerRejected", FailureKind.PROVIDER_REJECTION, f"Jotform rejected HTTP {status}"
    )


def _operation_failure(operation: str, kind: FailureKind, message: str) -> Failure:
    return Failure(kind, "jotform", operation, message)


def _write_branch(
    operation: str, branch: str, kind: FailureKind, message: str
) -> MutationAttempt[WriteResult]:
    return MutationAttempt.branch_result(
        branch, WriteResult(), Receipt(), _operation_failure(operation, kind, message)
    )


def _write_retry(
    operation: str, kind: FailureKind, message: str, delay: float = 0
) -> MutationAttempt[WriteResult]:
    return MutationAttempt.retry(_operation_failure(operation, kind, message), delay)
