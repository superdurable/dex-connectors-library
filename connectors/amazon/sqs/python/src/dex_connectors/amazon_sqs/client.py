# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Amazon SQS messaging and queue management over the JSON protocol.

Requests are SigV4-signed like the Go connector, and errors are classified from the
X-Amzn-Query-Error header and the JSON __type, never from provider message text, except
to recognize an invalid receipt handle.
"""

import base64
import binascii
import hashlib
import json
import re
import unicodedata
from collections.abc import Callable
from dataclasses import dataclass, field, replace
from datetime import UTC, datetime, timedelta
from enum import Enum
from typing import Any, TypeVar
from urllib.parse import urlsplit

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
from dex_connectors.sdk.projectconfig.broker import ConnectionNotSelectedError, CredentialBrokerRejectedError
from dex_connectors.sdk.projectconfig.storage import ObjectNotFoundError
from dex_connectors.sdk.providerhttp import (
    MAX_ERROR_BODY_BYTES,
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
    CHANGE_MESSAGE_VISIBILITY_DEFINITION,
    CHANGE_MESSAGE_VISIBILITY_OPERATION_ID,
    CHANGED,
    CONNECTOR_ID,
    CREATE_QUEUE_DEFINITION,
    DEFECT,
    DELETE_MESSAGE_DEFINITION,
    DELETE_MESSAGE_OPERATION_ID,
    DELETE_QUEUE_DEFINITION,
    DELETED,
    EMPTY,
    GET_QUEUE_ATTRIBUTES_DEFINITION,
    GET_QUEUE_URL_DEFINITION,
    INVALID_RESPONSE,
    LIST_QUEUES_DEFINITION,
    PROVIDER_REJECTED,
    RECEIPT_HANDLE_INVALID,
    RECEIVE_MESSAGES_DEFINITION,
    RECEIVE_MESSAGES_OPERATION_ID,
    RECEIVED,
    SEND_MESSAGE_DEFINITION,
    SET_QUEUE_ATTRIBUTE_DEFINITION,
)
from .models import (
    ChangedMessageVisibility,
    ChangeMessageVisibilityInput,
    CreateQueueInput,
    DeletedMessage,
    DeleteMessageInput,
    ListQueuesInput,
    Message,
    MessageAttributeValue,
    QueueAttributes,
    QueueIdentity,
    QueueNameInput,
    QueuePage,
    QueueURLInput,
    ReceivedMessages,
    ReceiveMessagesInput,
    SendMessageInput,
    SentMessage,
    SetQueueAttributeInput,
)
from .sigv4 import sign_headers

MAXIMUM_MESSAGES_PER_RECEIVE = 10
MAXIMUM_WAIT_TIME_SECONDS = 20
MAXIMUM_VISIBILITY_TIMEOUT_SECONDS = 43200
_SIGNING_SERVICE = "sqs"
_OPERATION_DEADLINE_SECONDS = 25.0
_CONTENT_TYPE = "application/x-amz-json-1.0"
_TARGET_PREFIX = "AmazonSQS."
_REQUEST_ID_HEADER = "X-Amzn-Requestid"
_QUERY_ERROR_HEADER = "X-Amzn-Query-Error"
_FIFO_SUFFIX = ".fifo"
_MAXIMUM_QUEUE_URL_BYTES = 2048
_MAXIMUM_RECEIPT_HANDLE_BYTES = 4096
_MAXIMUM_MESSAGE_ID_BYTES = 128
_MAXIMUM_RECEIVE_REQUEST_ATTEMPT_ID_BYTES = 128
_DEFAULT_REGION = "us-east-1"
_DEFAULT_MAX_RESPONSE_BYTES = 4_194_304
_ERROR_CODE_PATTERN = re.compile(r"^[A-Za-z0-9.]{1,96}$")
_REGION_PATTERN = re.compile(r"^[a-z0-9](?:[a-z0-9-]{0,62}[a-z0-9])?$")
_REQUEST_ID_PATTERN = re.compile(r"^[A-Za-z0-9+/=._-]{1,128}$")
_ENDPOINT_PATH_PATTERN = re.compile(r"^(/[A-Za-z0-9._~-]+)*$")
_RECEIPT_HANDLE_MESSAGE_PATTERN = re.compile(r"receipt ?handle", re.IGNORECASE)
_QUEUE_NAME_PATTERN = re.compile(r"^[A-Za-z0-9_-]{1,80}$")
_QUEUE_OWNER_PATTERN = re.compile(r"^[A-Za-z0-9_-]{1,64}$")
_AMAZON_QUEUE_HOST_PATTERN = re.compile(r"^sqs\.([a-z0-9-]+)\.amazonaws\.(?:com|com\.cn|eu)$")
_MESSAGE_ATTRIBUTE_NAME_PATTERN = re.compile(r"^[A-Za-z0-9_.-]{1,256}$")
_INTEGER_PATTERN = re.compile(r"^[+-]?[0-9]+$")
_PARTITION_DNS_SUFFIXES = (
    (re.compile(r"^(us|eu|ap|sa|ca|me|af|il|mx)-\w+-\d+$"), "amazonaws.com"),
    (re.compile(r"^us-gov-\w+-\d+$"), "amazonaws.com"),
    (re.compile(r"^cn-\w+-\d+$"), "amazonaws.com.cn"),
    (re.compile(r"^eusc-de-\w+-\d+$"), "amazonaws.eu"),
)
_RECEIVED_SYSTEM_ATTRIBUTE_NAMES = (
    "ApproximateReceiveCount",
    "ApproximateFirstReceiveTimestamp",
    "SentTimestamp",
    "MessageGroupId",
    "MessageDeduplicationId",
    "SequenceNumber",
)
_THROTTLING_CODES = (
    "RequestThrottled",
    "ThrottlingException",
    "Throttling",
    "KmsThrottled",
    "AWS.SimpleQueueService.RequestThrottled",
)
_RECEIPT_HANDLE_CODES = (
    "ReceiptHandleIsInvalid",
    "InvalidIdFormat",
    "MessageNotInflight",
    "AWS.SimpleQueueService.MessageNotInflight",
)
_CREDENTIAL_CODES = (
    "InvalidClientTokenId",
    "UnrecognizedClientException",
    "SignatureDoesNotMatch",
    "IncompleteSignature",
    "ExpiredToken",
    "InvalidSecurity",
    "MissingAuthenticationToken",
    "InvalidAccessKeyId",
    "AWS.SimpleQueueService.InvalidSecurity",
)
_AUTHORIZATION_CODES = (
    "AccessDenied",
    "AccessDeniedException",
    "KmsAccessDenied",
    "KmsDisabled",
    "KmsInvalidState",
    "KmsNotFound",
    "KmsOptInRequired",
    "KmsInvalidKeyUsage",
)
Output = TypeVar("Output")
ZERO_TIME = datetime(1, 1, 1, tzinfo=UTC)
_MAXIMUM_ACCESS_KEY_ID_BYTES = 128
_MAXIMUM_SECRET_ACCESS_KEY_BYTES = 256
_MAXIMUM_SESSION_TOKEN_BYTES = 4096


def validate_credentials(credentials: Credentials) -> None:
    """Reject credentials that cannot be sent in a SigV4 Authorization header, like Go."""
    access_key_id = credentials.access_key_id.reveal()
    if (
        not is_header_safe_credential(access_key_id)
        or len(access_key_id) > _MAXIMUM_ACCESS_KEY_ID_BYTES
        or any(character in access_key_id for character in "/,=")
    ):
        raise ValueError(
            "SQS access key ID is required and must be printable ASCII without spaces, slashes, commas, "
            "or equals signs"
        )
    secret_access_key = credentials.secret_access_key.reveal()
    if (
        not secret_access_key
        or len(secret_access_key.encode("utf-8", "surrogatepass")) > _MAXIMUM_SECRET_ACCESS_KEY_BYTES
        or any(unicodedata.category(character) == "Cc" for character in secret_access_key)
    ):
        raise ValueError("SQS secret access key is required and cannot contain control characters")
    session_token = credentials.session_token.reveal()
    if session_token and (
        not is_header_safe_credential(session_token) or len(session_token) > _MAXIMUM_SESSION_TOKEN_BYTES
    ):
        raise ValueError("SQS session token must be printable ASCII without spaces")


@dataclass(frozen=True, slots=True)
class _Queue:
    url: str
    name: str
    is_fifo: bool
    amazon_region: str


class _Outcome(Enum):
    RETRY = "retry"
    RECEIPT_HANDLE_INVALID = "receiptHandleInvalid"
    REJECTED = "rejected"
    DEFECT = "defect"


@dataclass(frozen=True, slots=True)
class _Classified:
    outcome: _Outcome
    failure: Failure
    retry_after_seconds: float = 0
    request_id: str = ""
    status_code: int = 0
    error_code: str = ""


@dataclass(frozen=True, slots=True)
class _ErrorResponse:
    status: int
    code: str = ""
    request_id: str = ""
    retry_after_seconds: float = 0
    is_about_receipt_handle: bool = False


@dataclass(frozen=True, slots=True)
class _Session:
    call: Call
    credentials: Credentials = field(repr=False)


class _RequestNotBuiltError(ValueError):
    """The request could not be encoded or signed."""


class Client:
    """One signing Region and endpoint, redirect-safe HTTP client, and credential source."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
        now: Callable[[], datetime] | None = None,
    ) -> None:
        if config is None:
            raise ValueError("SQS configuration is required")
        if credentials is None:
            raise ValueError("credential provider is required")
        region = config.region or _DEFAULT_REGION
        if not _REGION_PATTERN.fullmatch(region):
            raise ValueError("SQS region must be a Region code such as eu-west-1")
        self.endpoint, self.is_amazon_endpoint = _resolve_endpoint(config.endpoint, region)
        if config.default_queue_url:
            try:
                _parse_queue_url(config.default_queue_url)
            except ValueError as error:
                raise ValueError(f"SQS defaultQueueUrl: {error}") from None
        max_messages = config.max_messages_per_receive or MAXIMUM_MESSAGES_PER_RECEIVE
        wait_seconds = config.receive_wait_seconds or MAXIMUM_WAIT_TIME_SECONDS
        max_response_bytes = config.max_response_bytes or _DEFAULT_MAX_RESPONSE_BYTES
        if not 1 <= max_messages <= MAXIMUM_MESSAGES_PER_RECEIVE:
            raise ValueError(f"SQS maxMessagesPerReceive must be from 1 to {MAXIMUM_MESSAGES_PER_RECEIVE}")
        if not 1 <= wait_seconds <= MAXIMUM_WAIT_TIME_SECONDS:
            raise ValueError(f"SQS receiveWaitSeconds must be from 1 to {MAXIMUM_WAIT_TIME_SECONDS}")
        if max_response_bytes < 1:
            raise ValueError("SQS maxResponseBytes must be positive")
        self.region = region
        self.default_queue_url = config.default_queue_url
        self.max_messages_per_receive = max_messages
        self.receive_wait_seconds = wait_seconds
        self.max_response_bytes = max_response_bytes
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(_OPERATION_DEADLINE_SECONDS)
        self.now = now or (lambda: datetime.now(UTC))

    def receive_messages(self) -> "ReceiveMessagesOperation":
        """Bind the receiveMessages Mutation to this client."""
        return ReceiveMessagesOperation(self)

    def delete_message(self) -> "DeleteMessageOperation":
        """Bind the deleteMessage Mutation to this client."""
        return DeleteMessageOperation(self)

    def change_message_visibility(self) -> "ChangeMessageVisibilityOperation":
        """Bind the changeMessageVisibility Mutation to this client."""
        return ChangeMessageVisibilityOperation(self)

    def send_message(self) -> "SendMessageOperation":
        """Send one message to an Amazon SQS queue."""
        return SendMessageOperation(self)

    def list_queues(self) -> "ListQueuesOperation":
        """List one bounded page of Amazon SQS queues."""
        return ListQueuesOperation(self)

    def create_queue(self) -> "CreateQueueOperation":
        """Create an Amazon SQS queue with explicit settings."""
        return CreateQueueOperation(self)

    def get_queue_url(self) -> "GetQueueURLOperation":
        """Resolve an Amazon SQS queue name to its URL."""
        return GetQueueURLOperation(self)

    def get_queue_attributes(self) -> "GetQueueAttributesOperation":
        """Read settings from an Amazon SQS queue."""
        return GetQueueAttributesOperation(self)

    def set_queue_attribute(self) -> "SetQueueAttributeOperation":
        """Replace one setting on an Amazon SQS queue."""
        return SetQueueAttributeOperation(self)

    def delete_queue(self) -> "DeleteQueueOperation":
        """Delete an Amazon SQS queue and its messages."""
        return DeleteQueueOperation(self)

    async def aclose(self) -> None:
        """Close the owned provider HTTP client after application shutdown."""
        await self.http_client.aclose()

    async def start_session(self, call: Call, operation: str) -> _Session | Failure:
        """Resolve and validate the access key once per operation.

        A transient credential failure returns an AVAILABILITY Failure, which Retries; any other
        returned Failure selects defect.
        """
        try:
            credentials = await self.credentials.resolve(call)
        except Exception as error:
            if not _is_terminal_credential_error(error):
                return _failure(
                    operation,
                    FailureKind.AVAILABILITY,
                    "SQS connection credentials are temporarily unavailable; nothing was sent",
                )
            credentials = None
        try:
            if credentials is None:
                raise ValueError("terminal credential failure")
            validate_credentials(credentials)
        except Exception:
            return _failure(
                operation,
                FailureKind.AUTHENTICATION,
                "SQS connection credentials are unavailable; save an access key ID and secret access key for "
                "the connection",
            )
        return _Session(call, credentials)

    def resolve_queue(self, queue_url: str) -> _Queue:
        """Use the input or default queue and require an Amazon queue to match the signing Region."""
        queue_url = queue_url or self.default_queue_url
        if not queue_url:
            raise ValueError("queueUrl is required because the connection has no defaultQueueUrl")
        queue = _parse_queue_url(queue_url)
        if self.is_amazon_endpoint and queue.amazon_region and queue.amazon_region != self.region:
            raise ValueError(
                f"queueUrl is in Region {queue.amazon_region} but the connection signs for {self.region}; "
                f"set region to {queue.amazon_region}"
            )
        return queue

    async def exchange(
        self,
        session: _Session,
        action: str,
        document: dict[str, Any],
        *,
        sort_keys: bool = False,
    ) -> httpx.Response:
        """Sign and send one JSON-protocol request; the caller closes the streaming response."""
        try:
            encoded = json.dumps(document, separators=(",", ":"), ensure_ascii=False, sort_keys=sort_keys)
            for character in ("&", "<", ">", "\u2028", "\u2029"):
                encoded = encoded.replace(character, f"\\u{ord(character):04x}")
            body = encoded.encode()
            headers = sign_headers(
                method="POST",
                url=self.endpoint,
                headers={"Content-Type": _CONTENT_TYPE, "X-Amz-Target": _TARGET_PREFIX + action},
                body=body,
                access_key_id=session.credentials.access_key_id.reveal(),
                secret_access_key=session.credentials.secret_access_key.reveal(),
                session_token=session.credentials.session_token.reveal(),
                region=self.region,
                service=_SIGNING_SERVICE,
                signing_time=self.now(),
            )
            request = self.http_client.build_request("POST", self.endpoint, content=body, headers=headers)
        except (ValueError, TypeError, httpx.HTTPError):
            raise _RequestNotBuiltError("SQS request could not be built") from None
        response, _ = await send_traced(self.http_client, request)
        return response

    async def read_error_response(self, response: httpx.Response, credentials: Credentials) -> _ErrorResponse:
        """Read the error code from the query-compatibility header and the JSON __type."""
        code = ""
        query_code = str(response.headers.get(_QUERY_ERROR_HEADER, "")).partition(";")[0]
        if _ERROR_CODE_PATTERN.fullmatch(query_code) and not _contains_credential(query_code, credentials):
            code = query_code
        error = _ErrorResponse(
            response.status_code,
            code,
            _safe_request_id(response.headers),
            parse_retry_after(str(response.headers.get("Retry-After", "")), self.now()),
        )
        try:
            contents = await read_bounded_body(response, MAX_ERROR_BODY_BYTES)
        except (BodyTooLargeError, ProviderTransportError):
            return error
        try:
            document = json.loads(contents)
            if not isinstance(document, dict):
                return error
            error_type = _optional_string(document, "__type")
            message = _optional_string(document, "message")
        except (ValueError, UnicodeDecodeError):
            return error
        type_code = error_type.partition("#")[2] if "#" in error_type else error_type
        type_code = type_code.partition(":")[0]
        if _ERROR_CODE_PATTERN.fullmatch(type_code) and not _contains_credential(type_code, credentials):
            error = replace(error, code=type_code)
        return replace(error, is_about_receipt_handle=bool(_RECEIPT_HANDLE_MESSAGE_PATTERN.search(message)))

    def receipt(self, call: Call, request_id: str, object_id: str) -> Receipt:
        """Correlate the call with the SQS request ID and the queue or message."""
        return Receipt(
            call_id=call.id,
            provider=CONNECTOR_ID,
            observed_at=self.now().astimezone(UTC),
            idempotency_key=call.idempotency_key,
            provider_object_id=object_id,
            provider_request_id=request_id,
        )

    async def send_acknowledgement(
        self, session: _Session, operation: str, subject: str, action: str, document: dict[str, Any]
    ) -> str | _Classified:
        """Send a delete or visibility change; return the request ID or a classified failure."""
        try:
            response = await self.exchange(session, action, document)
        except _RequestNotBuiltError as error:
            return _Classified(_Outcome.DEFECT, _failure(operation, FailureKind.LOCAL_DEFECT, str(error)))
        except ProviderTransportError:
            return _Classified(_Outcome.RETRY, _transport_failure(operation, subject))
        if not 200 <= response.status_code < 300:
            classified = _classify_error_response(
                operation, subject, await self.read_error_response(response, session.credentials)
            )
            return classified
        await response.aclose()
        return _safe_request_id(response.headers)


class ReceiveMessagesOperation:
    """Long-poll one queue for up to ten messages."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("SQS client is required")
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return manifest identity, branches, and retry defaults."""
        return RECEIVE_MESSAGES_DEFINITION

    def idempotency_key(self, call_id: CallID, input: ReceiveMessagesInput) -> IdempotencyKey:
        """Use the Call ID, which FIFO queues receive as ReceiveRequestAttemptId."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: ReceiveMessagesInput) -> MutationAttempt[ReceivedMessages]:
        """Receive once; a FIFO retry repeats the same attempt ID so SQS returns the same batch."""
        client = self.client
        operation = RECEIVE_MESSAGES_OPERATION_ID
        try:
            queue, document = self._build_request(input)
        except ValueError as error:
            failure = _failure(operation, FailureKind.VALIDATION, str(error))
            return MutationAttempt.branch_result(DEFECT, ReceivedMessages(), Receipt(), failure)
        if queue.is_fifo:
            attempt_id = str(call.idempotency_key)
            if (
                not attempt_id
                or len(attempt_id.encode("utf-8", "surrogatepass"))
                > _MAXIMUM_RECEIVE_REQUEST_ATTEMPT_ID_BYTES
                or not _is_printable_token(attempt_id)
            ):
                message = "idempotency key is missing or not a valid ReceiveRequestAttemptId"
                failure = _failure(operation, FailureKind.LOCAL_DEFECT, message)
                return MutationAttempt.branch_result(DEFECT, ReceivedMessages(), Receipt(), failure)
            document["ReceiveRequestAttemptId"] = attempt_id
        session = await client.start_session(call, operation)
        if isinstance(session, Failure):
            return _session_failure_attempt(session, ReceivedMessages())
        batch = ReceivedMessages(queue.url, queue.is_fifo)
        try:
            response = await client.exchange(session, "ReceiveMessage", document)
        except _RequestNotBuiltError as error:
            failure = _failure(operation, FailureKind.LOCAL_DEFECT, str(error))
            return MutationAttempt.branch_result(DEFECT, batch, Receipt(), failure)
        except ProviderTransportError:
            return MutationAttempt.retry(_transport_failure(operation, "receive"))
        if not 200 <= response.status_code < 300:
            classified = _classify_error_response(
                operation, "receive", await client.read_error_response(response, session.credentials)
            )
            receipt = client.receipt(call, classified.request_id, queue.url)
            return _mutation_for_failure(classified, receipt, "", batch)
        receipt = client.receipt(call, _safe_request_id(response.headers), queue.url)
        try:
            contents = await read_bounded_body(response, client.max_response_bytes)
        except BodyTooLargeError:
            message = "SQS receive batch exceeds maxResponseBytes; lower maxMessages"
            failure = _failure(operation, FailureKind.RESPONSE_TOO_LARGE, message)
            return MutationAttempt.branch_result(INVALID_RESPONSE, batch, receipt, failure)
        except ProviderTransportError:
            return MutationAttempt.retry(_transport_failure(operation, "receive"))
        if _contains_credential(contents.decode("utf-8", "replace"), session.credentials):
            failure = _failure(
                operation, FailureKind.PROTOCOL, "SQS receive batch contains the connection's credentials"
            )
            return MutationAttempt.branch_result(INVALID_RESPONSE, batch, receipt, failure)
        try:
            messages = _decode_receive_response(contents, document["MaxNumberOfMessages"])
        except ValueError as error:
            message = "SQS returned an invalid receive batch: " + str(error)
            failure = _failure(operation, FailureKind.PROTOCOL, message)
            return MutationAttempt.branch_result(INVALID_RESPONSE, batch, receipt, failure)
        batch = replace(batch, messages=messages)
        return MutationAttempt.branch_result(RECEIVED if messages else EMPTY, batch, receipt, None)

    def _build_request(self, input: ReceiveMessagesInput) -> tuple[_Queue, dict[str, Any]]:
        client = self.client
        queue = client.resolve_queue(input.queue_url)
        max_messages = input.max_messages or client.max_messages_per_receive
        if not 1 <= max_messages <= MAXIMUM_MESSAGES_PER_RECEIVE:
            raise ValueError(
                f"maxMessages must be from 1 to {MAXIMUM_MESSAGES_PER_RECEIVE}, or zero for the connection's "
                "maxMessagesPerReceive"
            )
        wait_seconds = (
            client.receive_wait_seconds if input.wait_time_seconds is None else input.wait_time_seconds
        )
        if not 0 <= wait_seconds <= MAXIMUM_WAIT_TIME_SECONDS:
            raise ValueError(f"waitTimeSeconds must be from 0 to {MAXIMUM_WAIT_TIME_SECONDS}")
        timeout = input.visibility_timeout_seconds
        if timeout is not None and not 0 <= timeout <= MAXIMUM_VISIBILITY_TIMEOUT_SECONDS:
            raise ValueError(
                f"visibilityTimeoutSeconds must be from 0 to {MAXIMUM_VISIBILITY_TIMEOUT_SECONDS}"
            )
        document: dict[str, Any] = {
            "QueueUrl": queue.url,
            "MaxNumberOfMessages": max_messages,
            "WaitTimeSeconds": wait_seconds,
        }
        if timeout is not None:
            document["VisibilityTimeout"] = timeout
        document["AttributeNames"] = list(_RECEIVED_SYSTEM_ATTRIBUTE_NAMES)
        document["MessageSystemAttributeNames"] = list(_RECEIVED_SYSTEM_ATTRIBUTE_NAMES)
        document["MessageAttributeNames"] = ["All"]
        return queue, document


class DeleteMessageOperation:
    """Acknowledge one received message by deleting it."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("SQS client is required")
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return manifest identity, branches, and retry defaults."""
        return DELETE_MESSAGE_DEFINITION

    def idempotency_key(self, call_id: CallID, input: DeleteMessageInput) -> IdempotencyKey:
        """Use the Call ID; deleting the same receipt handle again is safe."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: DeleteMessageInput) -> MutationAttempt[DeletedMessage]:
        """Delete by receipt handle."""
        client = self.client
        operation = DELETE_MESSAGE_OPERATION_ID
        try:
            queue = _validate_acknowledgement(client, input.queue_url, input.receipt_handle, input.message_id)
        except ValueError as error:
            failure = _failure(operation, FailureKind.VALIDATION, str(error))
            return MutationAttempt.branch_result(DEFECT, DeletedMessage(), Receipt(), failure)
        session = await client.start_session(call, operation)
        if isinstance(session, Failure):
            return _session_failure_attempt(session, DeletedMessage())
        deleted = DeletedMessage(queue.url, input.message_id)
        result = await client.send_acknowledgement(
            session,
            operation,
            "message deletion",
            "DeleteMessage",
            {"QueueUrl": queue.url, "ReceiptHandle": input.receipt_handle},
        )
        request_id = result.request_id if isinstance(result, _Classified) else result
        receipt = client.receipt(call, request_id, _message_object_id(queue, input.message_id))
        if isinstance(result, _Classified):
            return _mutation_for_failure(result, receipt, RECEIPT_HANDLE_INVALID, deleted)
        return MutationAttempt.branch_result(DELETED, deleted, receipt, None)


class ChangeMessageVisibilityOperation:
    """Release or extend one received message's visibility timeout."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("SQS client is required")
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return manifest identity, branches, and retry defaults."""
        return CHANGE_MESSAGE_VISIBILITY_DEFINITION

    def idempotency_key(self, call_id: CallID, input: ChangeMessageVisibilityInput) -> IdempotencyKey:
        """Use the Call ID; the bounded retry policy limits lease extensions after a lost response."""
        return IdempotencyKey(str(call_id))

    async def invoke(
        self, call: Call, input: ChangeMessageVisibilityInput
    ) -> MutationAttempt[ChangedMessageVisibility]:
        """Set the visibility timeout; zero releases the message for redelivery."""
        client = self.client
        operation = CHANGE_MESSAGE_VISIBILITY_OPERATION_ID
        try:
            queue = _validate_acknowledgement(client, input.queue_url, input.receipt_handle, input.message_id)
            if not 0 <= input.visibility_timeout_seconds <= MAXIMUM_VISIBILITY_TIMEOUT_SECONDS:
                raise ValueError(
                    f"visibilityTimeoutSeconds must be from 0 to {MAXIMUM_VISIBILITY_TIMEOUT_SECONDS}"
                )
        except ValueError as error:
            failure = _failure(operation, FailureKind.VALIDATION, str(error))
            return MutationAttempt.branch_result(DEFECT, ChangedMessageVisibility(), Receipt(), failure)
        session = await client.start_session(call, operation)
        if isinstance(session, Failure):
            return _session_failure_attempt(session, ChangedMessageVisibility())
        changed = ChangedMessageVisibility(queue.url, input.message_id, input.visibility_timeout_seconds)
        result = await client.send_acknowledgement(
            session,
            operation,
            "visibility change",
            "ChangeMessageVisibility",
            {
                "QueueUrl": queue.url,
                "ReceiptHandle": input.receipt_handle,
                "VisibilityTimeout": input.visibility_timeout_seconds,
            },
        )
        request_id = result.request_id if isinstance(result, _Classified) else result
        receipt = client.receipt(call, request_id, _message_object_id(queue, input.message_id))
        is_repeated_release = (
            input.visibility_timeout_seconds == 0 and call.context is not None and call.context.attempt > 1
        )
        if isinstance(result, _Classified) and not (
            is_repeated_release and result.outcome is _Outcome.RECEIPT_HANDLE_INVALID
        ):
            return _mutation_for_failure(result, receipt, RECEIPT_HANDLE_INVALID, changed)
        # An earlier release may have taken effect, and a released message is no longer in flight.
        observed_at = receipt.observed_at
        assert isinstance(observed_at, datetime)
        changed = replace(
            changed, visible_after=observed_at + timedelta(seconds=input.visibility_timeout_seconds)
        )
        return MutationAttempt.branch_result(CHANGED, changed, receipt, None)


def _mutation_for_failure(
    classified: _Classified, receipt: Receipt, receipt_handle_invalid: str, value: Output
) -> MutationAttempt[Output]:
    if classified.outcome is _Outcome.RETRY:
        return MutationAttempt.retry(classified.failure, classified.retry_after_seconds)
    if classified.outcome is _Outcome.RECEIPT_HANDLE_INVALID and receipt_handle_invalid:
        return MutationAttempt.branch_result(receipt_handle_invalid, value, receipt, classified.failure)
    if classified.outcome is _Outcome.DEFECT:
        return MutationAttempt.branch_result(DEFECT, value, receipt, classified.failure)
    return MutationAttempt.branch_result(PROVIDER_REJECTED, value, receipt, classified.failure)


def _classify_error_response(operation: str, subject: str, response: _ErrorResponse) -> _Classified:
    status, code = response.status, response.code

    def classified(outcome: _Outcome, kind: FailureKind, message: str) -> _Classified:
        return _Classified(
            outcome,
            _failure(operation, kind, message),
            response.retry_after_seconds,
            response.request_id,
            status,
            code,
        )

    def status_message(prefix: str) -> str:
        return f"{prefix} with HTTP {status} {code}" if code else f"{prefix} with HTTP {status}"

    if status == 429 or code in _THROTTLING_CODES:
        return classified(_Outcome.RETRY, FailureKind.RATE_LIMIT, "SQS throttled the " + subject)
    if code == "RequestTimeout" or status == 408:
        return classified(_Outcome.RETRY, FailureKind.TRANSPORT, "SQS timed out the " + subject)
    if status >= 500 and status != 501:
        message = status_message("SQS is temporarily unable to serve the " + subject)
        return classified(_Outcome.RETRY, FailureKind.AVAILABILITY, message)
    if code in _RECEIPT_HANDLE_CODES or (
        code in ("InvalidParameterValue", "InvalidParameterValueException")
        and response.is_about_receipt_handle
    ):
        message = (
            status_message("SQS no longer accepts the receipt handle for the " + subject)
            + "; the message may be delivered again"
        )
        return classified(_Outcome.RECEIPT_HANDLE_INVALID, FailureKind.NOT_FOUND, message)
    if code in ("QueueDoesNotExist", "AWS.SimpleQueueService.NonExistentQueue"):
        message = (
            status_message("SQS rejected the " + subject)
            + " because the queue does not exist; check queueUrl and region"
        )
        return classified(_Outcome.REJECTED, FailureKind.NOT_FOUND, message)
    if code in ("OverLimit", "AWS.SimpleQueueService.OverLimit"):
        message = (
            status_message("SQS rejected the " + subject)
            + " because the queue holds too many in-flight messages; delete or release received messages"
        )
        return classified(_Outcome.REJECTED, FailureKind.PROVIDER_REJECTION, message)
    if code in ("RequestTimeTooSkewed", "SignatureExpired"):
        message = (
            "SQS rejected the "
            + subject
            + " because the Worker clock differs from AWS by more than 5 minutes"
        )
        return classified(_Outcome.REJECTED, FailureKind.AUTHENTICATION, message)
    if code in _CREDENTIAL_CODES or status == 401:
        message = (
            status_message("SQS rejected the connection credentials for the " + subject)
            + "; replace the access key or session token"
        )
        return classified(_Outcome.REJECTED, FailureKind.AUTHENTICATION, message)
    if code in _AUTHORIZATION_CODES or status == 403:
        return classified(
            _Outcome.REJECTED, FailureKind.AUTHORIZATION, status_message("SQS denied the " + subject)
        )
    if status not in (400, 401, 403, 404, 411, 413, 414, 415, 422, 501):
        # A status without evidence of a refusal leaves the request outcome unknown.
        message = status_message("SQS answered the " + subject + " ambiguously")
        return classified(_Outcome.RETRY, FailureKind.AVAILABILITY, message)
    message = status_message("SQS rejected the " + subject)
    return classified(_Outcome.REJECTED, FailureKind.PROVIDER_REJECTION, message)


def _decode_receive_response(contents: bytes, max_messages: int) -> tuple[Message, ...]:
    try:
        document = json.loads(contents)
        if not isinstance(document, dict):
            raise ValueError()
        raw_messages = document.get("Messages")
        items = [] if raw_messages is None else _list(raw_messages)
        received = [_structural_message(item) for item in items]
    except (ValueError, UnicodeDecodeError):
        raise ValueError("the document is not a ReceiveMessage response") from None
    if len(received) > max_messages:
        raise ValueError("the batch holds more messages than requested")
    return tuple(_decode_message(item) for item in received)


def _structural_message(value: Any) -> dict[str, Any]:
    """Check the JSON types Go's decoder requires before semantic validation."""
    document = {} if value is None else _object(value)
    for name in ("MessageId", "ReceiptHandle", "MD5OfBody", "Body"):
        _optional_string(document, name)
    attributes = document.get("Attributes")
    if attributes is not None and any(
        not isinstance(item, str) and item is not None for item in _object(attributes).values()
    ):
        raise ValueError("attributes must be strings")
    message_attributes = document.get("MessageAttributes")
    if message_attributes is not None:
        for attribute in _object(message_attributes).values():
            attribute_document = {} if attribute is None else _object(attribute)
            for name in ("DataType", "StringValue", "BinaryValue"):
                _optional_string(attribute_document, name)
            binary = attribute_document.get("BinaryValue")
            if binary:
                try:
                    base64.b64decode(binary, validate=True)
                except (binascii.Error, ValueError):
                    raise ValueError("binary value is not base64") from None
    return document


def _decode_message(received: dict[str, Any]) -> Message:
    message_id = _optional_string(received, "MessageId")
    if not message_id or not _is_valid_message_id(message_id):
        raise ValueError("a message ID is missing or not printable")
    receipt_handle = _optional_string(received, "ReceiptHandle")
    if not _is_valid_receipt_handle(receipt_handle):
        raise ValueError("a receipt handle is missing or not printable")
    body = received.get("Body")
    if not isinstance(body, str):
        raise ValueError("a message body is missing or not UTF-8")
    try:
        encoded_body = body.encode("utf-8")
    except UnicodeEncodeError:
        raise ValueError("a message body is missing or not UTF-8") from None
    md5_of_body = _optional_string(received, "MD5OfBody")
    if md5_of_body != hashlib.md5(encoded_body, usedforsecurity=False).hexdigest():
        raise ValueError("a message body does not match its MD5 digest")
    attributes = {name: value or "" for name, value in (received.get("Attributes") or {}).items()}
    count_text = attributes.get("ApproximateReceiveCount", "")
    if not _INTEGER_PATTERN.fullmatch(count_text) or int(count_text) < 1:
        raise ValueError("a receive count is not a positive integer")
    try:
        sent_at = _epoch_milliseconds(attributes.get("SentTimestamp", ""))
    except ValueError:
        raise ValueError("a sent timestamp is not epoch milliseconds") from None
    try:
        first_received_at = _epoch_milliseconds(attributes.get("ApproximateFirstReceiveTimestamp", ""))
    except ValueError:
        raise ValueError("a first-receive timestamp is not epoch milliseconds") from None
    message_attributes: dict[str, MessageAttributeValue] = {}
    for name, value in (received.get("MessageAttributes") or {}).items():
        attribute = value or {}
        data_type = attribute.get("DataType") or ""
        if not _MESSAGE_ATTRIBUTE_NAME_PATTERN.fullmatch(name) or not data_type:
            raise ValueError("a message attribute has an invalid name, data type, or value")
        binary = attribute.get("BinaryValue") or ""
        canonical_binary = (
            base64.b64encode(base64.b64decode(binary, validate=True)).decode() if binary else ""
        )
        message_attributes[name] = MessageAttributeValue(
            data_type, attribute.get("StringValue") or "", canonical_binary
        )
    return Message(
        message_id=message_id,
        receipt_handle=receipt_handle,
        body=body,
        md5_of_body=md5_of_body,
        sent_at=sent_at,
        first_received_at=first_received_at,
        receive_count=int(count_text),
        message_group_id=attributes.get("MessageGroupId", ""),
        message_deduplication_id=attributes.get("MessageDeduplicationId", ""),
        sequence_number=attributes.get("SequenceNumber", ""),
        message_attributes=message_attributes,
    )


def _epoch_milliseconds(value: str) -> datetime:
    if not value:
        return ZERO_TIME
    if not _INTEGER_PATTERN.fullmatch(value) or int(value) < 0:
        raise ValueError("timestamp is not epoch milliseconds")
    return datetime(1970, 1, 1, tzinfo=UTC) + timedelta(milliseconds=int(value))


def _resolve_endpoint(configured: str, region: str) -> tuple[str, bool]:
    is_amazon_endpoint = not configured
    if is_amazon_endpoint:
        suffix = next(
            (suffix for pattern, suffix in _PARTITION_DNS_SUFFIXES if pattern.fullmatch(region)), ""
        )
        if not suffix:
            raise ValueError(
                "SQS region is not an Amazon SQS Region; set endpoint for an SQS-compatible server"
            )
        configured = f"https://sqs.{region}.{suffix}"
    try:
        validated = validate_base_url(configured)
    except ValueError as error:
        raise ValueError(f"SQS endpoint: {error}") from None
    parsed = urlsplit(validated)
    if not _ENDPOINT_PATH_PATTERN.fullmatch(parsed.path) or "%" in parsed.path:
        raise ValueError("SQS endpoint path may contain only letters, digits, and - . _ ~ segments")
    if not parsed.path:
        validated += "/"
    return validated, is_amazon_endpoint


def _parse_queue_url(queue_url: str) -> _Queue:
    invalid = ValueError(
        "queueUrl must be a queue URL such as https://sqs.eu-west-1.amazonaws.com/123456789012/orders"
    )
    if len(queue_url.encode("utf-8", "surrogatepass")) > _MAXIMUM_QUEUE_URL_BYTES or any(
        ord(character) < 0x21 or ord(character) > 0x7E for character in queue_url
    ):
        raise invalid
    try:
        parsed = urlsplit(queue_url)
        hostname = parsed.hostname
    except ValueError:
        raise invalid from None
    if (
        parsed.scheme not in ("https", "http")
        or not hostname
        or "@" in parsed.netloc
        or "?" in queue_url
        or "#" in queue_url
        or "%" in parsed.path
    ):
        raise invalid
    owner, separator, name = parsed.path.removeprefix("/").partition("/")
    if not separator or not _QUEUE_OWNER_PATTERN.fullmatch(owner):
        raise invalid
    is_fifo = name.endswith(_FIFO_SUFFIX)
    base_name = name.removesuffix(_FIFO_SUFFIX)
    if not _QUEUE_NAME_PATTERN.fullmatch(base_name) or len(name) > 80:
        raise ValueError(
            "queueUrl must end with a queue name of 1 to 80 letters, digits, hyphens, and underscores, "
            "including any .fifo suffix"
        )
    match = _AMAZON_QUEUE_HOST_PATTERN.fullmatch(hostname)
    return _Queue(queue_url, name, is_fifo, match.group(1) if match else "")


def _validate_acknowledgement(client: Client, queue_url: str, receipt_handle: str, message_id: str) -> _Queue:
    queue = client.resolve_queue(queue_url)
    if not _is_valid_receipt_handle(receipt_handle):
        raise ValueError("receiptHandle must be the handle receiveMessages returned for the message")
    if not _is_valid_message_id(message_id):
        raise ValueError("messageId must be blank or the message ID receiveMessages returned")
    return queue


def _is_valid_receipt_handle(receipt_handle: str) -> bool:
    return (
        bool(receipt_handle)
        and len(receipt_handle.encode("utf-8", "surrogatepass")) <= _MAXIMUM_RECEIPT_HANDLE_BYTES
        and _is_printable_token(receipt_handle)
    )


def _is_valid_message_id(message_id: str) -> bool:
    return len(message_id.encode("utf-8", "surrogatepass")) <= _MAXIMUM_MESSAGE_ID_BYTES and (
        not message_id or _is_printable_token(message_id)
    )


def _is_printable_token(value: str) -> bool:
    return all("!" <= character <= "~" for character in value)


def _message_object_id(queue: _Queue, message_id: str) -> str:
    return f"{queue.url}#{message_id}" if message_id else queue.url


def _contains_credential(value: str, credentials: Credentials) -> bool:
    secrets = (credentials.secret_access_key.reveal(), credentials.session_token.reveal())
    return any(secret and secret in value for secret in secrets)


def _safe_request_id(headers: httpx.Headers) -> str:
    request_id = str(headers.get(_REQUEST_ID_HEADER, ""))
    return request_id if _REQUEST_ID_PATTERN.fullmatch(request_id) else ""


def _transport_failure(operation: str, subject: str) -> Failure:
    return _failure(
        operation, FailureKind.TRANSPORT, "SQS could not be reached or did not finish the " + subject
    )


def _is_terminal_credential_error(error: Exception) -> bool:
    """Report a credential failure that no later attempt resolves without a person."""
    # The generated connection module imports this module, so its predicate loads lazily.
    from ._generated.connection import is_credential_material_error

    return is_credential_material_error(error) or isinstance(
        error,
        (
            ReauthorizationRequiredError,
            ObjectNotFoundError,
            ConnectionNotSelectedError,
            CredentialBrokerRejectedError,
        ),
    )


def _session_failure_attempt(failure: Failure, empty: Any) -> MutationAttempt[Any]:
    """Retry a transient credential failure; select defect for any other session failure."""
    if failure.kind == FailureKind.AVAILABILITY:
        return MutationAttempt.retry(failure)
    return MutationAttempt.branch_result(DEFECT, empty, Receipt(), failure)


def _failure(operation: str, kind: FailureKind, message: str) -> Failure:
    return Failure(kind, CONNECTOR_ID, operation, message)


def _object(value: Any) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError("expected a JSON object")
    return value


def _list(value: Any) -> list[Any]:
    if not isinstance(value, list):
        raise ValueError("expected a JSON array")
    return value


def _optional_string(document: dict[str, Any], name: str) -> str:
    value = document.get(name)
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValueError(f"{name} must be a string")
    return value


class SendMessageOperation:
    """Send one message to an Amazon SQS queue."""

    def __init__(self, client: Client) -> None:
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated operation definition."""
        return SEND_MESSAGE_DEFINITION

    def idempotency_key(self, call_id: CallID, input: SendMessageInput) -> IdempotencyKey:
        """Use the stable Dex call ID to correlate retries."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: SendMessageInput) -> MutationAttempt[SentMessage]:
        """Send one message to an Amazon SQS queue."""
        return await _send_message(self._client, call, input)


class ListQueuesOperation:
    """List one bounded page of Amazon SQS queues."""

    def __init__(self, client: Client) -> None:
        self._client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated operation definition."""
        return LIST_QUEUES_DEFINITION

    async def invoke(self, call: Call, input: ListQueuesInput) -> QueryAttempt[QueuePage]:
        """List one bounded page of Amazon SQS queues."""
        return await _list_queues(self._client, call, input)


class CreateQueueOperation:
    """Create an Amazon SQS queue with explicit settings."""

    def __init__(self, client: Client) -> None:
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated operation definition."""
        return CREATE_QUEUE_DEFINITION

    def idempotency_key(self, call_id: CallID, input: CreateQueueInput) -> IdempotencyKey:
        """Use the stable Dex call ID to correlate retries."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: CreateQueueInput) -> MutationAttempt[QueueIdentity]:
        """Create an Amazon SQS queue with explicit settings."""
        return await _create_queue(self._client, call, input)


class GetQueueURLOperation:
    """Resolve an Amazon SQS queue name to its URL."""

    def __init__(self, client: Client) -> None:
        self._client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated operation definition."""
        return GET_QUEUE_URL_DEFINITION

    async def invoke(self, call: Call, input: QueueNameInput) -> QueryAttempt[QueueIdentity]:
        """Resolve an Amazon SQS queue name to its URL."""
        return await _get_queue_url(self._client, call, input)


class GetQueueAttributesOperation:
    """Read settings from an Amazon SQS queue."""

    def __init__(self, client: Client) -> None:
        self._client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated operation definition."""
        return GET_QUEUE_ATTRIBUTES_DEFINITION

    async def invoke(self, call: Call, input: QueueURLInput) -> QueryAttempt[QueueAttributes]:
        """Read settings from an Amazon SQS queue."""
        return await _get_queue_attributes(self._client, call, input)


class SetQueueAttributeOperation:
    """Replace one setting on an Amazon SQS queue."""

    def __init__(self, client: Client) -> None:
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated operation definition."""
        return SET_QUEUE_ATTRIBUTE_DEFINITION

    def idempotency_key(self, call_id: CallID, input: SetQueueAttributeInput) -> IdempotencyKey:
        """Use the stable Dex call ID to correlate retries."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: SetQueueAttributeInput) -> MutationAttempt[QueueIdentity]:
        """Replace one setting on an Amazon SQS queue."""
        return await _set_queue_attribute(self._client, call, input)


class DeleteQueueOperation:
    """Delete an Amazon SQS queue and its messages."""

    def __init__(self, client: Client) -> None:
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated operation definition."""
        return DELETE_QUEUE_DEFINITION

    def idempotency_key(self, call_id: CallID, input: QueueURLInput) -> IdempotencyKey:
        """Use the stable Dex call ID to correlate retries."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: QueueURLInput) -> MutationAttempt[QueueIdentity]:
        """Delete an Amazon SQS queue and its messages."""
        return await _delete_queue(self._client, call, input)


QueueOutput = TypeVar("QueueOutput")
_QUEUE_MISSING_CODES = {"QueueDoesNotExist", "AWS.SimpleQueueService.NonExistentQueue"}
_QUEUE_SETTING_BOUNDS = {
    "VisibilityTimeout": (0, 43_200),
    "ReceiveMessageWaitTimeSeconds": (0, 20),
    "DelaySeconds": (0, 900),
    "MaximumMessageSize": (1024, 1_048_576),
}
_REFUSAL_STATUSES = {400, 401, 403, 404, 411, 413, 414, 415, 422}
_SEND_OPERATION = "sendMessage"


@dataclass(frozen=True, slots=True)
class _QueueExchange:
    body: bytes = b""
    request_id: str = ""
    classified: _Classified | None = None
    has_invalid_body: bool = False


async def _list_queues(client: Client, call: Call, input: ListQueuesInput) -> QueryAttempt[QueuePage]:
    operation = "listQueues"
    max_results = input.max_results or 100
    empty = QueuePage()
    if (
        type(max_results) is not int
        or not 1 <= max_results <= 1000
        or not _valid_text(input.queue_name_prefix, 80)
        or not _valid_text(input.next_token, 1024)
    ):
        return _queue_query_branch(
            operation, "defect", empty, FailureKind.VALIDATION, "SQS queue filter or page token is invalid"
        )
    request: dict[str, Any] = {"MaxResults": max_results}
    if input.queue_name_prefix:
        request["QueueNamePrefix"] = input.queue_name_prefix
    if input.next_token:
        request["NextToken"] = input.next_token
    exchange = await _queue_request(client, call, operation, "queue list", "ListQueues", request)
    if exchange.classified is not None:
        return _queue_query_failure(exchange.classified, exchange.has_invalid_body, empty)
    try:
        document = _queue_document(exchange.body)
        urls = document.get("QueueUrls")
        token = _optional_string(document, "NextToken")
        if urls is None:
            urls = []
        if not isinstance(urls, list) or len(urls) > max_results or len(token.encode()) > 1024:
            raise ValueError("invalid queue page")
        for url in urls:
            if not isinstance(url, str):
                raise ValueError("invalid queue URL")
            _parse_queue_url(url)
    except (ValueError, TypeError):
        return _queue_query_branch(
            operation, "invalidResponse", empty, FailureKind.PROTOCOL, "SQS returned invalid queue list"
        )
    return QueryAttempt.branch_result("page", QueuePage(tuple(urls), token), Receipt())


async def _create_queue(
    client: Client, call: Call, input: CreateQueueInput
) -> MutationAttempt[QueueIdentity]:
    operation = "createQueue"
    if not _valid_queue_name(input.queue_name) or not _valid_queue_creation(input):
        return _queue_mutation_branch(operation, QueueIdentity(), "SQS queue name or attributes are invalid")
    exchange = await _queue_request(
        client,
        call,
        operation,
        "queue creation",
        "CreateQueue",
        {"QueueName": input.queue_name, "Attributes": input.attributes or None},
    )
    if exchange.classified is not None:
        return _queue_mutation_failure(client, call, exchange, QueueIdentity())
    identity = _named_queue_identity(exchange.body, input.queue_name)
    if identity is None:
        return MutationAttempt.retry(
            _failure(operation, FailureKind.PROTOCOL, "SQS returned invalid created queue URL")
        )
    return MutationAttempt.branch_result(
        "created", identity, client.receipt(call, exchange.request_id, identity.queue_url)
    )


async def _get_queue_url(client: Client, call: Call, input: QueueNameInput) -> QueryAttempt[QueueIdentity]:
    operation = "getQueueURL"
    empty = QueueIdentity()
    if not _valid_queue_name(input.queue_name):
        return _queue_query_branch(
            operation, "defect", empty, FailureKind.VALIDATION, "SQS queue name is invalid"
        )
    exchange = await _queue_request(
        client, call, operation, "queue lookup", "GetQueueUrl", {"QueueName": input.queue_name}
    )
    if exchange.classified is not None:
        return _queue_query_failure(exchange.classified, exchange.has_invalid_body, empty, allow_missing=True)
    identity = _named_queue_identity(exchange.body, input.queue_name)
    if identity is None:
        return _queue_query_branch(
            operation, "invalidResponse", empty, FailureKind.PROTOCOL, "SQS returned invalid queue URL"
        )
    return QueryAttempt.branch_result("found", identity, Receipt())


async def _get_queue_attributes(
    client: Client, call: Call, input: QueueURLInput
) -> QueryAttempt[QueueAttributes]:
    operation = "getQueueAttributes"
    empty = QueueAttributes(attributes={})
    try:
        queue = client.resolve_queue(input.queue_url)
    except ValueError:
        return _queue_query_branch(
            operation, "defect", empty, FailureKind.VALIDATION, "SQS queue URL is invalid"
        )
    exchange = await _queue_request(
        client,
        call,
        operation,
        "queue attribute read",
        "GetQueueAttributes",
        {"QueueUrl": queue.url, "AttributeNames": ["All"]},
    )
    if exchange.classified is not None:
        return _queue_query_failure(exchange.classified, exchange.has_invalid_body, empty, allow_missing=True)
    try:
        attributes = _queue_document(exchange.body).get("Attributes")
        if not isinstance(attributes, dict) or len(attributes) > 128:
            raise ValueError("invalid queue attributes")
        values: dict[str, str] = {}
        for key, value in attributes.items():
            if value is None:
                value = ""
            if (
                not key
                or not _valid_text(key, 128)
                or not isinstance(value, str)
                or len(value.encode()) > 1 << 20
            ):
                raise ValueError("invalid queue attribute")
            values[key] = value
    except (ValueError, TypeError):
        return _queue_query_branch(
            operation, "invalidResponse", empty, FailureKind.PROTOCOL, "SQS returned invalid queue attributes"
        )
    return QueryAttempt.branch_result("found", QueueAttributes(queue.url, values), Receipt())


async def _set_queue_attribute(
    client: Client,
    call: Call,
    input: SetQueueAttributeInput,
) -> MutationAttempt[QueueIdentity]:
    operation = "setQueueAttribute"
    try:
        queue = client.resolve_queue(input.queue_url)
    except ValueError:
        return _queue_mutation_branch(operation, QueueIdentity(), "SQS queue URL is invalid")
    if not _valid_queue_setting(input.attribute_name, input.attribute_value):
        return _queue_mutation_branch(operation, QueueIdentity(), "SQS queue setting is invalid")
    return await _queue_write(
        client,
        call,
        queue,
        operation,
        "queue attribute update",
        "SetQueueAttributes",
        "updated",
        {"Attributes": {input.attribute_name: input.attribute_value}},
    )


async def _delete_queue(client: Client, call: Call, input: QueueURLInput) -> MutationAttempt[QueueIdentity]:
    operation = "deleteQueue"
    try:
        queue = client.resolve_queue(input.queue_url)
    except ValueError:
        return _queue_mutation_branch(operation, QueueIdentity(), "SQS queue URL is invalid")
    return await _queue_write(client, call, queue, operation, "queue deletion", "DeleteQueue", "deleted", {})


async def _queue_write(
    client: Client,
    call: Call,
    queue: _Queue,
    operation: str,
    subject: str,
    action: str,
    branch: str,
    document: dict[str, Any],
) -> MutationAttempt[QueueIdentity]:
    exchange = await _queue_request(
        client, call, operation, subject, action, {"QueueUrl": queue.url, **document}
    )
    if exchange.classified is not None:
        return _queue_mutation_failure(client, call, exchange, QueueIdentity(), queue.url)
    return MutationAttempt.branch_result(
        branch, QueueIdentity(queue.url), client.receipt(call, exchange.request_id, queue.url)
    )


async def _send_message(client: Client, call: Call, input: SendMessageInput) -> MutationAttempt[SentMessage]:
    empty = SentMessage()
    try:
        queue = client.resolve_queue(input.queue_url)
    except ValueError:
        return _queue_mutation_branch(_SEND_OPERATION, empty, "SQS queue URL is invalid")
    group = input.message_group_id
    if (
        not _valid_send_body(input.body)
        or queue.is_fifo
        and not group
        or len(group) > 128
        or group
        and not _is_printable_token(group)
    ):
        return _queue_mutation_branch(_SEND_OPERATION, empty, "SQS message body or group ID is invalid")
    try:
        fence = Fence(
            call, SEND_MESSAGE_DEFINITION.step_defaults.execute_method_timeout, max_sends=call.max_sends
        )
    except ValueError:
        failure = _failure(
            _SEND_OPERATION, FailureKind.LOCAL_DEFECT, "SQS send fence could not be initialized"
        )
        return MutationAttempt.branch_result("defect", empty, Receipt(), failure)
    decision = await fence.decide()
    if decision.kind == DecisionKind.FAIL_CLOSED:
        return _checkpoint_retry("SQS send checkpoint is unavailable")
    if decision.kind == DecisionKind.READ_BACK_REQUIRED:
        failure = _failure(_SEND_OPERATION, FailureKind.TRANSPORT, "SQS send outcome could not be confirmed")
        return MutationAttempt.uncertain(empty, failure, Receipt())
    prior = decision.prior_send_upper_bound
    session = await client.start_session(call, _SEND_OPERATION)
    if isinstance(session, Failure):
        if session.kind == FailureKind.AVAILABILITY:
            return MutationAttempt.retry(session)
        try:
            await fence.record_not_sent()
        except DispatchNotAllowedError:
            # An earlier send still needs confirmation.
            pass
        except CheckpointError:
            return _checkpoint_retry("SQS unsent checkpoint could not be recorded")
        if prior:
            return MutationAttempt.retry(session)
        return MutationAttempt.branch_result("defect", empty, Receipt(), session)
    document = {"QueueUrl": queue.url, "MessageBody": input.body}
    if group:
        document["MessageGroupId"] = group
    if queue.is_fifo:
        document["MessageDeduplicationId"] = str(call.idempotency_key)
    final_send = prior + 1 >= call.max_sends
    try:
        response = await fence.dispatch(lambda _deadline: client.exchange(session, "SendMessage", document))
    except _RequestNotBuiltError:
        try:
            await fence.record_not_sent()
        except (CheckpointError, DispatchNotAllowedError):
            return _checkpoint_retry("SQS unsent checkpoint could not be recorded")
        failure = _failure(_SEND_OPERATION, FailureKind.LOCAL_DEFECT, "SQS send request could not be built")
        return (
            MutationAttempt.retry(failure)
            if prior
            else MutationAttempt.branch_result("defect", empty, Receipt(), failure)
        )
    except ProviderTransportError:
        return _send_unknown(final_send, _transport_failure(_SEND_OPERATION, "message send"))
    except (CheckpointError, DispatchNotAllowedError, InsufficientAttemptTimeError, WriteWindowTimeoutError):
        return _checkpoint_retry("SQS send dispatch checkpoint is unavailable")
    try:
        return await _classify_send(
            client, call, session, response, input.body, queue, fence, prior, final_send
        )
    finally:
        await response.aclose()


async def _classify_send(
    client: Client,
    call: Call,
    session: _Session,
    response: httpx.Response,
    body: str,
    queue: _Queue,
    fence: Fence,
    prior_sends: int,
    final_send: bool,
) -> MutationAttempt[SentMessage]:
    if not 200 <= response.status_code < 300:
        error = await client.read_error_response(response, session.credentials)
        classified = _classify_error_response(_SEND_OPERATION, "message send", error)
        if classified.outcome == _Outcome.RETRY and error.status in (429, 503):
            try:
                await fence.record_can_resend()
            except CheckpointError:
                return _checkpoint_retry("SQS resend checkpoint could not be recorded")
            return MutationAttempt.retry(classified.failure, classified.retry_after_seconds)
        if (
            classified.outcome != _Outcome.RETRY
            and not prior_sends
            and _definite_refusal(error.status, error.code)
        ):
            try:
                await fence.record_can_resend()
            except CheckpointError:
                return _checkpoint_retry("SQS refusal checkpoint is unavailable")
            return MutationAttempt.branch_result(
                "providerRejected", SentMessage(), Receipt(), classified.failure
            )
        return _send_unknown(final_send, classified.failure)
    try:
        contents = await read_bounded_body(response, 65_536)
    except (ProviderTransportError, BodyTooLargeError):
        return _send_unknown(
            final_send, _failure(_SEND_OPERATION, FailureKind.TRANSPORT, "SQS send response was interrupted")
        )
    try:
        document = _queue_document(contents)
        message_id = _optional_string(document, "MessageId")
        checksum = _optional_string(document, "MD5OfMessageBody")
        expected_checksum = hashlib.md5(body.encode(), usedforsecurity=False).hexdigest()
        if (
            not message_id
            or not _is_valid_message_id(message_id)
            or checksum != expected_checksum
            or _contains_credential(message_id, session.credentials)
        ):
            raise ValueError("invalid message receipt")
    except (ValueError, TypeError):
        return _send_unknown(
            final_send,
            _failure(
                _SEND_OPERATION,
                FailureKind.PROTOCOL,
                "SQS send response has no usable message ID or checksum",
            ),
        )
    value = SentMessage(queue.url, message_id, checksum)
    receipt = client.receipt(call, _safe_request_id(response.headers), _message_object_id(queue, message_id))
    return MutationAttempt.branch_result("sent", value, receipt)


async def _queue_request(
    client: Client,
    call: Call,
    operation: str,
    subject: str,
    action: str,
    request: dict[str, Any],
) -> _QueueExchange:
    session = await client.start_session(call, operation)
    if isinstance(session, Failure):
        outcome = _Outcome.RETRY if session.kind == FailureKind.AVAILABILITY else _Outcome.DEFECT
        return _QueueExchange(classified=_Classified(outcome, session))
    try:
        response = await client.exchange(session, action, request, sort_keys=True)
    except _RequestNotBuiltError:
        failure = _failure(operation, FailureKind.LOCAL_DEFECT, f"SQS {subject} request failed")
        return _QueueExchange(classified=_Classified(_Outcome.DEFECT, failure))
    except ProviderTransportError:
        return _QueueExchange(classified=_Classified(_Outcome.RETRY, _transport_failure(operation, subject)))
    try:
        if not 200 <= response.status_code < 300:
            error = await client.read_error_response(response, session.credentials)
            return _QueueExchange(classified=_classify_error_response(operation, subject, error))
        request_id = _safe_request_id(response.headers)
        try:
            contents = await read_bounded_body(response, client.max_response_bytes)
        except BodyTooLargeError:
            failure = _failure(
                operation, FailureKind.RESPONSE_TOO_LARGE, f"SQS {subject} response was too large"
            )
            return _QueueExchange(classified=_Classified(_Outcome.REJECTED, failure), has_invalid_body=True)
        except ProviderTransportError:
            return _QueueExchange(
                classified=_Classified(_Outcome.RETRY, _transport_failure(operation, subject))
            )
        if _contains_credential(contents.decode("utf-8", "replace"), session.credentials):
            failure = _failure(
                operation, FailureKind.PROTOCOL, "SQS response contained connection credentials"
            )
            return _QueueExchange(classified=_Classified(_Outcome.REJECTED, failure), has_invalid_body=True)
        return _QueueExchange(contents, request_id)
    finally:
        await response.aclose()


def _queue_query_failure(
    classified: _Classified,
    has_invalid_body: bool,
    empty: QueueOutput,
    *,
    allow_missing: bool = False,
) -> QueryAttempt[QueueOutput]:
    if classified.outcome == _Outcome.RETRY:
        return QueryAttempt.retry(classified.failure, classified.retry_after_seconds)
    if allow_missing and classified.error_code in _QUEUE_MISSING_CODES:
        return QueryAttempt.branch_result("missing", empty, Receipt())
    if has_invalid_body:
        branch = "invalidResponse"
    else:
        branch = "defect" if classified.outcome == _Outcome.DEFECT else "providerRejected"
    return QueryAttempt.branch_result(branch, empty, Receipt(), classified.failure)


def _queue_mutation_failure(
    client: Client,
    call: Call,
    exchange: _QueueExchange,
    empty: QueueOutput,
    object_id: str = "",
) -> MutationAttempt[QueueOutput]:
    classified = exchange.classified
    assert classified is not None
    has_prior_attempt = call.context is not None and call.context.attempt > 1
    if (
        classified.outcome == _Outcome.RETRY
        or exchange.has_invalid_body
        or (has_prior_attempt and classified.outcome == _Outcome.DEFECT)
        or (
            classified.status_code
            and (has_prior_attempt or not _definite_refusal(classified.status_code, classified.error_code))
        )
    ):
        return MutationAttempt.retry(classified.failure, classified.retry_after_seconds)
    branch = "defect" if classified.outcome == _Outcome.DEFECT else "providerRejected"
    receipt = client.receipt(call, classified.request_id, object_id)
    return MutationAttempt.branch_result(branch, empty, receipt, classified.failure)


def _definite_refusal(status: int, code: str) -> bool:
    return status in _REFUSAL_STATUSES and bool(code)


def _queue_query_branch(
    operation: str,
    branch: str,
    value: QueueOutput,
    kind: FailureKind,
    message: str,
) -> QueryAttempt[QueueOutput]:
    return QueryAttempt.branch_result(branch, value, Receipt(), _failure(operation, kind, message))


def _queue_mutation_branch(operation: str, value: QueueOutput, message: str) -> MutationAttempt[QueueOutput]:
    return MutationAttempt.branch_result(
        "defect", value, Receipt(), _failure(operation, FailureKind.VALIDATION, message)
    )


def _checkpoint_retry(message: str) -> MutationAttempt[SentMessage]:
    return MutationAttempt.retry(_failure(_SEND_OPERATION, FailureKind.AVAILABILITY, message))


def _send_unknown(final_send: bool, failure: Failure) -> MutationAttempt[SentMessage]:
    if final_send:
        return MutationAttempt.uncertain(SentMessage(), failure, Receipt())
    return MutationAttempt.retry(failure)


def _queue_document(body: bytes) -> dict[str, Any]:
    value = json.loads(body)
    return {} if value is None else _object(value)


def _named_queue_identity(body: bytes, queue_name: str) -> QueueIdentity | None:
    try:
        url = _optional_string(_queue_document(body), "QueueUrl")
        queue = _parse_queue_url(url)
    except (ValueError, TypeError):
        return None
    return QueueIdentity(url) if queue.name == queue_name else None


def _valid_queue_name(name: str) -> bool:
    return len(name) <= 80 and _QUEUE_NAME_PATTERN.fullmatch(name.removesuffix(".fifo")) is not None


def _valid_queue_creation(input: CreateQueueInput) -> bool:
    attributes = input.attributes or {}
    if len(attributes) > 6 or input.queue_name.endswith(".fifo") != (attributes.get("FifoQueue") == "true"):
        return False
    return all(
        (key == "FifoQueue" and value == "true") or _valid_queue_setting(key, value)
        for key, value in attributes.items()
    )


def _valid_queue_setting(key: str, value: str) -> bool:
    if key not in _QUEUE_SETTING_BOUNDS or not re.fullmatch(r"(?:0|[1-9][0-9]{0,6})", value):
        return False
    lower, upper = _QUEUE_SETTING_BOUNDS[key]
    return lower <= int(value) <= upper


def _valid_send_body(body: str) -> bool:
    try:
        return bool(body) and len(body.encode()) <= 256 * 1024
    except UnicodeEncodeError:
        return False


def _valid_text(value: str, limit: int) -> bool:
    try:
        return len(value.encode()) <= limit and "\r" not in value and "\n" not in value
    except UnicodeEncodeError:
        return False
