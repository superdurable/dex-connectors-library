# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Bounded Databricks job_run reads with Go-compatible outcomes."""

from __future__ import annotations

import json
import re
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from functools import partial
from typing import Any, TypeVar
from urllib.parse import quote, urlencode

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
    CANCEL_JOB_RUN_DEFINITION,
    CREATE_JOB_DEFINITION,
    DELETE_JOB_DEFINITION,
    GET_JOB_DEFINITION,
    GET_JOB_RUN_DEFINITION,
    LIST_JOB_RUNS_DEFINITION,
    LIST_JOBS_DEFINITION,
    RUN_JOB_DEFINITION,
    UPDATE_JOB_NAME_DEFINITION,
)
from .models import (
    CancelJobRunInput,
    CancelledJobRun,
    CreateJobInput,
    DeletedJob,
    DeleteJobInput,
    GetJobInput,
    GetJobRunInput,
    JobPage,
    JobRunPage,
    JobRunStatus,
    JobSummary,
    ListJobRunsInput,
    ListJobsInput,
    RunJobInput,
    StartedJobRun,
    UpdateJobNameInput,
)


@dataclass(frozen=True, slots=True)
class _Exchange:
    """One bounded provider response or request failure."""

    status: int = 0
    body: bytes = b""
    retry_after: float = 0
    error: str = ""


def _failure(kind: FailureKind, message: str) -> Failure:
    return Failure(kind, "databricks", "getJobRun", message)


def _branch(branch: str, kind: FailureKind, message: str) -> QueryAttempt[JobRunStatus]:
    return QueryAttempt.branch_result(branch, JobRunStatus(), Receipt(), _failure(kind, message))


def _retry(kind: FailureKind, message: str, delay: float = 0) -> QueryAttempt[JobRunStatus]:
    return QueryAttempt.retry(_failure(kind, message), delay)


def _valid_run_id(run_id: object) -> bool:
    return (
        isinstance(run_id, str)
        and 1 <= len(run_id) <= 19
        and run_id[0] != "0"
        and run_id.isascii()
        and run_id.isdecimal()
        and int(run_id) <= 9007199254740991
    )


def _decode_job_run(body: bytes, requested_run_id: str) -> JobRunStatus:
    raw: Any = json.loads(body)
    if not isinstance(raw, dict):
        raise ValueError("job_run data missing")
    status = raw.get("status")
    legacy_state = raw.get("state")
    if (
        type(raw.get("run_id")) is not int
        or raw["run_id"] != int(requested_run_id)
        or not isinstance(status, dict)
        or not isinstance(status.get("state"), str)
        or not status["state"].strip()
    ):
        raise ValueError("job run identity or status missing")
    result_state = legacy_state.get("result_state", "") if isinstance(legacy_state, dict) else ""
    if not isinstance(result_state, str):
        raise ValueError("job run result state is invalid")
    return JobRunStatus(requested_run_id, result_state, status["state"])


class Client:
    """Resolve an API token per call and execute bounded jobs requests."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None or credentials is None:
            raise ValueError("Databricks configuration and credential source are required")
        if (
            config.timeout_seconds <= 0
            or type(config.max_response_bytes) is not int
            or config.max_response_bytes < 1
        ):
            raise ValueError("Databricks request limits must be positive")
        self.base_url = validate_base_url(config.base_url).rstrip("/")
        self.max_response_bytes = config.max_response_bytes
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(config.timeout_seconds)
        self._owns_client = http_client is None

    def get_job_run(self) -> GetJobRunOperation:
        """Bind the getJobRun Query to this client."""
        return GetJobRunOperation(self)

    def create_job(self) -> CreateJobOperation:
        """Create a notebook job on a Databricks cluster."""
        return CreateJobOperation(self)

    def update_job_name(self) -> UpdateJobNameOperation:
        """Replace the name of a Databricks job."""
        return UpdateJobNameOperation(self)

    def delete_job(self) -> DeleteJobOperation:
        """Delete a saved Databricks job by ID."""
        return DeleteJobOperation(self)

    def list_jobs(self) -> ListJobsOperation:
        """List one page of jobs and their names."""
        return ListJobsOperation(self)

    def get_job(self) -> GetJobOperation:
        """Read a Databricks job ID and name."""
        return GetJobOperation(self)

    def list_job_runs(self) -> ListJobRunsOperation:
        """List one page of runs for a Databricks job."""
        return ListJobRunsOperation(self)

    def run_job(self) -> RunJobOperation:
        """Start a Databricks job using the Dex call ID as a repeat token."""
        return RunJobOperation(self)

    def cancel_job_run(self) -> CancelJobRunOperation:
        """Ask Databricks to cancel a job run."""
        return CancelJobRunOperation(self)

    async def aclose(self) -> None:
        """Close the HTTP client when this client created it."""
        if self._owns_client:
            await self.http_client.aclose()

    async def _get(self, call: Call, run_id: str) -> _Exchange:
        return await self._request(call, "GET", "/runs/get?run_id=" + quote(run_id, safe=""))

    async def _resolve_token(self, call: Call) -> str | None:
        try:
            credential = await self.credentials.resolve(call)
            token = credential.api_token.reveal()
        except (ValueError, LookupError, OSError, AttributeError, ReauthorizationRequiredError):
            return None
        return token if is_header_safe_credential(token) else None

    async def _request(
        self,
        call: Call,
        method: str,
        path: str,
        payload: dict[str, object] | None = None,
        deadline: datetime | None = None,
    ) -> _Exchange:
        token = await self._resolve_token(call)
        if token is None:
            return _Exchange(error="credential")
        try:
            request = self.http_client.build_request(
                method,
                self.base_url + "/api/2.2/jobs" + path,
                headers={"Accept": "application/json", "Authorization": "Bearer " + token},
                json=payload,
            )
            response, _ = await send_traced(self.http_client, request)
        except (ProviderTransportError, httpx.HTTPError, ValueError):
            return _Exchange(error="request")
        try:
            retry_after = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
            try:
                body = await read_bounded_body(response, self.max_response_bytes)
            except BodyTooLargeError:
                return _Exchange(status=response.status_code, retry_after=retry_after, error="too_large")
            except ProviderTransportError:
                return _Exchange(status=response.status_code, retry_after=retry_after, error="interrupted")
            return _Exchange(status=response.status_code, body=body, retry_after=retry_after)
        finally:
            await response.aclose()


class GetJobRunOperation:
    """Read one job_run's ID, status, and result state."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated Query job_run."""
        return GET_JOB_RUN_DEFINITION

    async def invoke(self, call: Call, input: GetJobRunInput) -> QueryAttempt[JobRunStatus]:
        """Classify job_run lookup outcomes consistently with Go."""
        if not isinstance(input, GetJobRunInput) or not _valid_run_id(input.run_id):
            return _branch(
                "defect",
                FailureKind.VALIDATION,
                "job_run ID must be a positive decimal integer",
            )
        exchange = await self.client._get(call, input.run_id)
        if exchange.error == "credential":
            return _branch(
                "defect", FailureKind.AUTHENTICATION, "Databricks credentials are unavailable or invalid"
            )
        if exchange.error == "request":
            return _retry(FailureKind.TRANSPORT, "Databricks request failed")
        if exchange.status == 429:
            return _retry(FailureKind.RATE_LIMIT, "Databricks rate limited the request", exchange.retry_after)
        if exchange.status == 408 or exchange.status >= 500:
            return _retry(
                FailureKind.AVAILABILITY, "Databricks is temporarily unavailable", exchange.retry_after
            )
        if exchange.status == 404:
            return _branch("notFound", FailureKind.NOT_FOUND, "Databricks did not expose the job_run")
        if exchange.status != 200:
            return _branch(
                "providerRejected",
                FailureKind.PROVIDER_REJECTION,
                f"Databricks rejected HTTP {exchange.status}",
            )
        if exchange.error == "too_large":
            return _branch(
                "invalidResponse",
                FailureKind.RESPONSE_TOO_LARGE,
                "Databricks response exceeded the configured limit",
            )
        if exchange.error:
            return _retry(FailureKind.TRANSPORT, "Databricks response was interrupted")
        try:
            job_run_status = _decode_job_run(exchange.body, input.run_id)
        except (ValueError, TypeError, UnicodeDecodeError):
            return _branch(
                "invalidResponse", FailureKind.PROTOCOL, "Databricks returned invalid job_run JSON"
            )
        return QueryAttempt.branch_result("found", job_run_status, Receipt())


class CreateJobOperation:
    """Create a notebook job on a Databricks cluster."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated Mutation contract."""
        return CREATE_JOB_DEFINITION

    def idempotency_key(self, call_id: CallID, input: CreateJobInput) -> IdempotencyKey:
        """Preserve one call identity across retries."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: CreateJobInput) -> MutationAttempt[JobSummary]:
        """Validate the input and classify the provider outcome."""
        if (
            not input.name.strip()
            or not _valid_list_text(input.name, 255)
            or not input.notebook_path.startswith("/")
            or not _valid_list_text(input.notebook_path, 4096)
            or not _CLUSTER_ID.fullmatch(input.existing_cluster_id)
        ):
            return _mutation_branch(
                "createJob",
                JobSummary(),
                "defect",
                FailureKind.VALIDATION,
                "valid name, absolute notebook path, and cluster ID are required",
            )
        return await _create_job(self.client, call, input)


class UpdateJobNameOperation:
    """Replace the name of a Databricks job."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated Mutation contract."""
        return UPDATE_JOB_NAME_DEFINITION

    def idempotency_key(self, call_id: CallID, input: UpdateJobNameInput) -> IdempotencyKey:
        """Preserve one call identity across retries."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: UpdateJobNameInput) -> MutationAttempt[JobSummary]:
        """Validate the input and classify the provider outcome."""
        operation = "updateJobName"
        if not _valid_run_id(input.job_id) or not input.name.strip() or not _valid_list_text(input.name, 255):
            return _mutation_branch(
                operation,
                JobSummary(),
                "defect",
                FailureKind.VALIDATION,
                "valid job ID and replacement name are required",
            )
        return await _safe_write(
            self.client,
            call,
            operation,
            "/update",
            {"job_id": int(input.job_id), "new_settings": {"name": input.name}},
            "updated",
            JobSummary(),
            partial(_job_update, input.job_id, input.name),
        )


class DeleteJobOperation:
    """Delete a saved Databricks job by ID."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated Mutation contract."""
        return DELETE_JOB_DEFINITION

    def idempotency_key(self, call_id: CallID, input: DeleteJobInput) -> IdempotencyKey:
        """Preserve one call identity across retries."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: DeleteJobInput) -> MutationAttempt[DeletedJob]:
        """Validate the input and classify the provider outcome."""
        operation = "deleteJob"
        if not _valid_run_id(input.job_id):
            return _mutation_branch(
                operation,
                DeletedJob(),
                "defect",
                FailureKind.VALIDATION,
                "job ID must be a positive decimal integer",
            )
        return await _safe_write(
            self.client,
            call,
            operation,
            "/delete",
            {"job_id": int(input.job_id)},
            "deleted",
            DeletedJob(),
            partial(_job_deletion, input.job_id),
        )


class ListJobsOperation:
    """List one page of jobs and their names."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated Query contract."""
        return LIST_JOBS_DEFINITION

    async def invoke(self, call: Call, input: ListJobsInput) -> QueryAttempt[JobPage]:
        """Validate the input and classify the provider outcome."""
        operation = "listJobs"
        if (
            not _valid_limit(input.limit, 100)
            or not _valid_list_text(input.name, 4096)
            or not _valid_list_text(input.page_token, 4096)
        ):
            return _query_branch(
                operation, JobPage(), "defect", FailureKind.VALIDATION, "invalid name, page token, or limit"
            )
        path = _query_path("/list", name=input.name, page_token=input.page_token, limit=input.limit)
        return await _query(self.client, call, operation, path, "listed", JobPage(), _jobs_page)


class GetJobOperation:
    """Read a Databricks job ID and name."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated Query contract."""
        return GET_JOB_DEFINITION

    async def invoke(self, call: Call, input: GetJobInput) -> QueryAttempt[JobSummary]:
        """Validate the input and classify the provider outcome."""
        operation = "getJob"
        if not _valid_run_id(input.job_id):
            return _query_branch(
                operation,
                JobSummary(),
                "defect",
                FailureKind.VALIDATION,
                "job ID must be a positive decimal integer",
            )
        path = _query_path("/get", job_id=input.job_id)
        return await _query(
            self.client, call, operation, path, "found", JobSummary(), partial(_job_by_id, input.job_id), True
        )


class ListJobRunsOperation:
    """List one page of runs for a Databricks job."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated Query contract."""
        return LIST_JOB_RUNS_DEFINITION

    async def invoke(self, call: Call, input: ListJobRunsInput) -> QueryAttempt[JobRunPage]:
        """Validate the input and classify the provider outcome."""
        operation = "listJobRuns"
        if (
            not _valid_run_id(input.job_id)
            or not _valid_limit(input.limit, 25)
            or not _valid_list_text(input.page_token, 4096)
        ):
            return _query_branch(
                operation,
                JobRunPage(),
                "defect",
                FailureKind.VALIDATION,
                "invalid job ID, page token, or limit",
            )
        path = _query_path("/runs/list", job_id=input.job_id, page_token=input.page_token, limit=input.limit)
        return await _query(self.client, call, operation, path, "listed", JobRunPage(), _runs_page)


class RunJobOperation:
    """Start a Databricks job using the Dex call ID as a repeat token."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated Mutation contract."""
        return RUN_JOB_DEFINITION

    def idempotency_key(self, call_id: CallID, input: RunJobInput) -> IdempotencyKey:
        """Preserve one call identity across retries."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: RunJobInput) -> MutationAttempt[StartedJobRun]:
        """Validate the input and classify the provider outcome."""
        operation = "runJob"
        key = str(call.idempotency_key)
        if not _valid_run_id(input.job_id) or not key or len(key.encode()) > 64:
            return _mutation_branch(
                operation,
                StartedJobRun(),
                "defect",
                FailureKind.VALIDATION,
                "valid job ID and stable call identity are required",
            )
        return await _safe_write(
            self.client,
            call,
            operation,
            "/run-now",
            {"job_id": int(input.job_id), "idempotency_token": key},
            "started",
            StartedJobRun(),
            _started_run,
        )


class CancelJobRunOperation:
    """Ask Databricks to cancel a job run."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated Mutation contract."""
        return CANCEL_JOB_RUN_DEFINITION

    def idempotency_key(self, call_id: CallID, input: CancelJobRunInput) -> IdempotencyKey:
        """Preserve one call identity across retries."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: CancelJobRunInput) -> MutationAttempt[CancelledJobRun]:
        """Validate the input and classify the provider outcome."""
        operation = "cancelJobRun"
        if not _valid_run_id(input.run_id):
            return _mutation_branch(
                operation,
                CancelledJobRun(),
                "defect",
                FailureKind.VALIDATION,
                "run ID must be a positive decimal integer",
            )
        return await _safe_write(
            self.client,
            call,
            operation,
            "/runs/cancel",
            {"run_id": int(input.run_id)},
            "cancelled",
            CancelledJobRun(),
            partial(_cancelled_run, input.run_id),
        )


Output = TypeVar("Output")
Document = dict[str, object]
_CLUSTER_ID = re.compile(r"[A-Za-z0-9_-]{1,128}")
_REFUSALS = frozenset({400, 401, 403, 404, 411, 413, 414, 415, 422})


async def _query(
    client: Client,
    call: Call,
    operation: str,
    path: str,
    success: str,
    empty: Output,
    decode: Callable[[Document], Output],
    has_not_found_branch: bool = False,
) -> QueryAttempt[Output]:
    response = await client._request(call, "GET", path)
    if response.error == "credential":
        return _query_branch(
            operation,
            empty,
            "defect",
            FailureKind.AUTHENTICATION,
            "Databricks credentials are unavailable or invalid",
        )
    if response.error == "request":
        return QueryAttempt.retry(
            _operation_failure(operation, FailureKind.TRANSPORT, "Databricks request failed")
        )
    transient = _transient_status(response.status)
    if transient:
        return QueryAttempt.retry(_operation_failure(operation, *transient), response.retry_after)
    if response.status == 404 and has_not_found_branch:
        return _query_branch(
            operation, empty, "notFound", FailureKind.NOT_FOUND, "Databricks did not expose the resource"
        )
    if response.status != 200:
        return _query_branch(
            operation,
            empty,
            "providerRejected",
            FailureKind.PROVIDER_REJECTION,
            f"Databricks rejected HTTP {response.status}",
        )
    if response.error == "too_large":
        return _query_branch(
            operation,
            empty,
            "invalidResponse",
            FailureKind.RESPONSE_TOO_LARGE,
            "Databricks response exceeded the configured limit",
        )
    if response.error:
        return QueryAttempt.retry(
            _operation_failure(operation, FailureKind.TRANSPORT, "Databricks response was interrupted")
        )
    try:
        return QueryAttempt.branch_result(success, decode(_document(response.body)), Receipt())
    except (ValueError, UnicodeError):
        return _query_branch(
            operation,
            empty,
            "invalidResponse",
            FailureKind.PROTOCOL,
            "Databricks returned an invalid resource",
        )


async def _safe_write(
    client: Client,
    call: Call,
    operation: str,
    path: str,
    body: dict[str, object],
    success: str,
    empty: Output,
    decode: Callable[[bytes], tuple[Output, str]],
) -> MutationAttempt[Output]:
    response = await client._request(call, "POST", path, body)
    if response.error == "credential":
        return _mutation_branch(
            operation,
            empty,
            "defect",
            FailureKind.AUTHENTICATION,
            "Databricks credentials are unavailable or invalid",
        )
    if response.error == "request":
        return _mutation_retry(operation, FailureKind.TRANSPORT, "Databricks request failed")
    transient = _transient_status(response.status)
    if transient:
        return _mutation_retry(operation, *transient, response.retry_after)
    if response.status not in (200, 204):
        if _definite_refusal(response):
            if response.status == 404:
                return _mutation_branch(
                    operation,
                    empty,
                    "notFound",
                    FailureKind.NOT_FOUND,
                    "Databricks did not expose the resource",
                )
            return _mutation_branch(
                operation,
                empty,
                "providerRejected",
                FailureKind.PROVIDER_REJECTION,
                f"Databricks rejected HTTP {response.status}",
            )
        return _mutation_retry(
            operation, FailureKind.AVAILABILITY, "Databricks write outcome is unknown", response.retry_after
        )
    if response.error == "too_large" and operation == "runJob":
        return _mutation_retry(
            operation,
            FailureKind.RESPONSE_TOO_LARGE,
            "Databricks run response exceeded the configured limit",
            response.retry_after,
        )
    if response.error:
        return _mutation_retry(
            operation,
            FailureKind.TRANSPORT,
            "Databricks write response was interrupted",
            response.retry_after,
        )
    try:
        value, object_id = decode(response.body)
    except (ValueError, UnicodeError):
        return _mutation_retry(
            operation, FailureKind.PROTOCOL, "Databricks returned an invalid run ID", response.retry_after
        )
    return MutationAttempt.branch_result(success, value, _job_receipt(call, object_id))


async def _create_job(client: Client, call: Call, input: CreateJobInput) -> MutationAttempt[JobSummary]:
    operation = "createJob"
    try:
        fence = Fence(
            call, CREATE_JOB_DEFINITION.step_defaults.execute_method_timeout, max_sends=call.max_sends
        )
    except ValueError:
        return _mutation_branch(
            operation,
            JobSummary(),
            "defect",
            FailureKind.LOCAL_DEFECT,
            "job creation checkpoint could not be initialized",
        )
    decision = await fence.decide()
    if decision.kind == DecisionKind.FAIL_CLOSED:
        return _mutation_retry(operation, FailureKind.AVAILABILITY, "job creation checkpoint is unreadable")
    if decision.marker is not None and decision.marker.provider_id:
        return await _read_created_job(client, call, input, decision.marker.provider_id)
    if decision.kind == DecisionKind.READ_BACK_REQUIRED:
        return _uncertain_create(call, "earlier job creation may have applied without a confirmed ID")
    prior = decision.prior_send_upper_bound
    if await client._resolve_token(call) is None:
        if prior:
            return _mutation_retry(
                operation, FailureKind.AVAILABILITY, "earlier job creation may have succeeded"
            )
        if decision.kind == DecisionKind.SEND_ALLOWED:
            try:
                await fence.record_not_sent()
            except CheckpointError:
                # Credential failure still proves this attempt made no provider request.
                pass
        return _mutation_branch(
            operation,
            JobSummary(),
            "defect",
            FailureKind.AUTHENTICATION,
            "Databricks credentials are unavailable or invalid",
        )
    body: dict[str, object] = {
        "name": input.name,
        "tasks": [
            {
                "task_key": "main",
                "existing_cluster_id": input.existing_cluster_id,
                "notebook_task": {"notebook_path": input.notebook_path},
            }
        ],
    }
    final_send = prior + 1 >= call.max_sends
    try:
        response = await fence.dispatch(partial(client._request, call, "POST", "/create", body))
    except (CheckpointError, DispatchNotAllowedError, InsufficientAttemptTimeError):
        return _mutation_retry(
            operation, FailureKind.AVAILABILITY, "job creation was not dispatched after checkpoint"
        )
    except WriteWindowTimeoutError:
        return _unknown_create(call, final_send, "Databricks job creation outcome is unknown")
    if response.error == "credential" or response.status in (429, 503):
        await _record_can_resend(fence)
        if response.error == "credential":
            return _mutation_retry(
                operation,
                FailureKind.AUTHENTICATION,
                "Databricks credentials became unavailable before dispatch",
            )
        return _mutation_retry(
            operation,
            FailureKind.AVAILABILITY,
            "Databricks temporarily refused job creation",
            response.retry_after,
        )
    if response.error or response.status >= 500:
        return _unknown_create(
            call, final_send, "Databricks job creation outcome is unknown", response.retry_after
        )
    if response.status != 200:
        if prior or not _definite_refusal(response):
            return _unknown_create(
                call, final_send, "an earlier job creation may have applied before this refusal"
            )
        if not await _record_can_resend(fence):
            return _mutation_retry(operation, FailureKind.AVAILABILITY, "refusal checkpoint unavailable")
        return _mutation_branch(
            operation,
            JobSummary(),
            "providerRejected",
            FailureKind.PROVIDER_REJECTION,
            f"Databricks rejected job creation with HTTP {response.status}",
        )
    try:
        job_id = _provider_id(_field(_document(response.body), "job_id"))
    except (ValueError, UnicodeError):
        return _unknown_create(call, final_send, "Databricks accepted job creation without a usable job ID")
    try:
        await fence.record_provider_id(job_id)
    except CheckpointError:
        # An acknowledged ID remains a usable result when its recovery checkpoint fails.
        pass
    return MutationAttempt.branch_result(
        "created", JobSummary(job_id, input.name), _job_receipt(call, job_id)
    )


async def _record_can_resend(fence: Fence) -> bool:
    try:
        await fence.record_can_resend()
    except CheckpointError:
        return False
    return True


async def _read_created_job(
    client: Client, call: Call, input: CreateJobInput, job_id: str
) -> MutationAttempt[JobSummary]:
    response = await client._request(call, "GET", _query_path("/get", job_id=job_id))
    if response.error or response.status == 429 or response.status >= 500:
        return _mutation_retry(
            "createJob",
            FailureKind.AVAILABILITY,
            "created job read-back is unavailable",
            response.retry_after,
        )
    try:
        summary = _job_by_id(job_id, _document(response.body))
        if response.status != 200 or summary.name != input.name:
            raise ValueError
    except (ValueError, UnicodeError):
        return _uncertain_create(call, "created job could not be confirmed by ID and name")
    return MutationAttempt.branch_result("created", summary, _job_receipt(call, job_id))


def _unknown_create(
    call: Call, is_final_send: bool, message: str, delay: float = 0
) -> MutationAttempt[JobSummary]:
    if is_final_send:
        return _uncertain_create(call, message)
    return _mutation_retry("createJob", FailureKind.AVAILABILITY, message, delay)


def _uncertain_create(call: Call, message: str) -> MutationAttempt[JobSummary]:
    return MutationAttempt.uncertain(
        JobSummary(),
        _operation_failure("createJob", FailureKind.TRANSPORT, message),
        _job_receipt(call, ""),
    )


def _definite_refusal(response: _Exchange) -> bool:
    if response.error or response.status not in _REFUSALS:
        return False
    try:
        document = _document(response.body)
    except (ValueError, UnicodeError):
        return False
    keys = {key.casefold() for key in document}
    code = _field(document, "error_code")
    return isinstance(code, str) and bool(code) and not {"job_id", "run_id"} & keys


def _transient_status(status: int) -> tuple[FailureKind, str] | None:
    if status == 429:
        return FailureKind.RATE_LIMIT, "Databricks rate limited the request"
    if status == 408 or status >= 500:
        return FailureKind.AVAILABILITY, "Databricks is temporarily unavailable"
    return None


def _valid_list_text(value: str, maximum: int) -> bool:
    if any(character in value for character in "\0\r\n"):
        return False
    try:
        return len(value.encode()) <= maximum
    except UnicodeEncodeError:
        return False


def _valid_limit(value: int, maximum: int) -> bool:
    return type(value) is int and 0 <= value <= maximum


def _query_path(path: str, **parameters: str | int) -> str:
    values = sorted((name, value) for name, value in parameters.items() if value)
    return path + "?" + urlencode(values) if values else path


def _document(body: bytes) -> Document:
    value: object = json.loads(body)
    return _object(value)


def _object(value: object) -> Document:
    if value is None:
        return {}
    if not isinstance(value, dict):
        raise ValueError
    return value


def _field(document: Document, name: str) -> object:
    if name in document:
        return document[name]
    folded = name.casefold()
    return next((value for key, value in document.items() if key.casefold() == folded), None)


def _string(value: object) -> str:
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValueError
    return value


def _provider_id(value: object) -> str:
    if not isinstance(value, int) or isinstance(value, bool) or not 0 < value < 1 << 63:
        raise ValueError
    return str(value)


def _job_summary(document: Document) -> JobSummary:
    job_id = _provider_id(_field(document, "job_id"))
    name = _string(_field(_object(_field(document, "settings")), "name"))
    if not name.strip():
        raise ValueError
    return JobSummary(job_id, name)


def _job_by_id(job_id: str, document: Document) -> JobSummary:
    summary = _job_summary(document)
    if summary.id != job_id:
        raise ValueError
    return summary


def _page(document: Document, name: str, maximum: int) -> tuple[list[object], str]:
    token = _string(_field(document, "next_page_token"))
    entries = _field(document, name)
    if entries is None:
        entries = []
    if not _valid_list_text(token, 4096) or not isinstance(entries, list) or len(entries) > maximum:
        raise ValueError
    return entries, token


def _jobs_page(document: Document) -> JobPage:
    entries, token = _page(document, "jobs", 100)
    return JobPage(tuple(_job_summary(_object(entry)) for entry in entries), token)


def _runs_page(document: Document) -> JobRunPage:
    entries, token = _page(document, "runs", 25)
    runs = []
    for entry in entries:
        run = _object(entry)
        run_id = _provider_id(_field(run, "run_id"))
        status = _object(_field(run, "status"))
        termination = _object(_field(status, "termination_details"))
        _string(_field(termination, "code"))
        state = _string(_field(status, "state"))
        result = _string(_field(_object(_field(run, "state")), "result_state"))
        if not state.strip():
            raise ValueError
        runs.append(JobRunStatus(run_id, result, state))
    return JobRunPage(tuple(runs), token)


def _job_update(job_id: str, name: str, body: bytes) -> tuple[JobSummary, str]:
    return JobSummary(job_id, name), job_id


def _job_deletion(job_id: str, body: bytes) -> tuple[DeletedJob, str]:
    return DeletedJob(job_id), job_id


def _cancelled_run(run_id: str, body: bytes) -> tuple[CancelledJobRun, str]:
    return CancelledJobRun(run_id), run_id


def _started_run(body: bytes) -> tuple[StartedJobRun, str]:
    run_id = _provider_id(_field(_document(body), "run_id"))
    return StartedJobRun(run_id), run_id


def _job_receipt(call: Call, object_id: str) -> Receipt:
    return Receipt(
        call_id=call.id,
        provider="databricks",
        observed_at=datetime.now(UTC),
        idempotency_key=call.idempotency_key,
        provider_object_id=object_id,
    )


def _operation_failure(operation: str, kind: FailureKind, message: str) -> Failure:
    return Failure(kind, "databricks", operation, message)


def _query_branch(
    operation: str, value: Output, branch: str, kind: FailureKind, message: str
) -> QueryAttempt[Output]:
    return QueryAttempt.branch_result(branch, value, Receipt(), _operation_failure(operation, kind, message))


def _mutation_branch(
    operation: str, value: Output, branch: str, kind: FailureKind, message: str
) -> MutationAttempt[Output]:
    return MutationAttempt.branch_result(
        branch, value, Receipt(), _operation_failure(operation, kind, message)
    )


def _mutation_retry(
    operation: str, kind: FailureKind, message: str, delay: float = 0
) -> MutationAttempt[Output]:
    return MutationAttempt.retry(_operation_failure(operation, kind, message), delay)
