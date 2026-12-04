# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""ElevenLabs REST operations with Go-compatible classification."""

import base64
import json
import math
import re
from collections.abc import Callable
from dataclasses import dataclass as dataclass
from datetime import UTC, datetime
from datetime import timedelta as timedelta
from typing import Any, TypeVar
from urllib.parse import urlencode

import httpx
from dex_connectors.sdk import BranchDefinition as BranchDefinition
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
from dex_connectors.sdk import OperationRef as OperationRef
from dex_connectors.sdk import SecretString as SecretString
from dex_connectors.sdk import StepDefaults as StepDefaults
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
from dex_connectors.sdk.retry_policy import RetryPolicy as RetryPolicy
from dex_connectors.sdk.retry_policy import (
    default_connector_step_execute_retry_policy as default_connector_step_execute_retry_policy,
)

from ._generated.config import (
    Config as Config,
)
from ._generated.config import (
    Credentials as Credentials,
)
from ._generated.definitions import (
    CONNECTOR_ID as CONNECTOR_ID,
)
from ._generated.definitions import (
    CREATE_SPEECH_DEFINITION as CREATE_SPEECH_DEFINITION,
)
from ._generated.definitions import (
    CREATE_SPEECH_OPERATION_ID as CREATE_SPEECH_OPERATION_ID,
)
from ._generated.definitions import (
    CREATED as CREATED,
)
from ._generated.definitions import (
    DEFECT as DEFECT,
)
from ._generated.definitions import (
    DELETE_HISTORY_ITEM_DEFINITION,
    DELETE_VOICE_DEFINITION,
    EDIT_VOICE_METADATA_DEFINITION,
    GET_HISTORY_ITEM_DEFINITION,
    GET_VOICE_DEFINITION,
    LIST_HISTORY_ITEMS_DEFINITION,
    LIST_MODELS_DEFINITION,
    UPDATE_VOICE_SETTINGS_DEFINITION,
)
from ._generated.definitions import (
    INVALID_RESPONSE as INVALID_RESPONSE,
)
from ._generated.definitions import (
    LIST_VOICES_DEFINITION as LIST_VOICES_DEFINITION,
)
from ._generated.definitions import (
    LIST_VOICES_OPERATION_ID as LIST_VOICES_OPERATION_ID,
)
from ._generated.definitions import (
    LISTED as LISTED,
)
from ._generated.definitions import (
    PROVIDER_REJECTED as PROVIDER_REJECTED,
)
from .models import (
    CreateSpeechInput,
    CreateSpeechOutput,
    DeletedHistoryItem,
    DeletedVoice,
    EditedVoiceMetadata,
    EditVoiceMetadataInput,
    GetVoiceInput,
    HistoryItemIdentityInput,
    HistoryItemMetadata,
    HistoryItemsPage,
    ListHistoryItemsInput,
    ListModelsInput,
    ListVoicesInput,
    ListVoicesOutput,
    ModelMetadata,
    ModelsList,
    UpdatedVoiceSettings,
    UpdateVoiceSettingsInput,
    Voice,
)

DEFAULT_MODEL_ID = "eleven_multilingual_v2"
SPEECH_OUTPUT_FORMAT = "mp3_44100_128"
_DEFAULT_BASE_URL = "https://api.elevenlabs.io"
_DEFAULT_TIMEOUT_SECONDS = 120
_DEFAULT_MAX_RESPONSE_BYTES = 2_097_152
_MAX_PAGE_SIZE = 100
_VOICE_ID = re.compile(r"[A-Za-z0-9_-]{1,128}")
_CREDENTIAL_MESSAGE = "connection credentials are unavailable or invalid"

Output = TypeVar("Output")


class Client:
    """One redirect-safe HTTP client and call-time credential source."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None:
            raise ValueError("elevenlabs configuration is required")
        if credentials is None:
            raise ValueError("elevenlabs credential source is required")
        if config.timeout_seconds < 0 or config.max_response_bytes < 0:
            raise ValueError("elevenlabs timeout and maxResponseBytes must be positive")
        self.base_url = validate_base_url(config.base_url or _DEFAULT_BASE_URL)
        self.max_response_bytes = config.max_response_bytes or _DEFAULT_MAX_RESPONSE_BYTES
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(
            config.timeout_seconds or _DEFAULT_TIMEOUT_SECONDS
        )

    def list_voices(self) -> "ListVoicesOperation":
        """Bind the voice listing Query to this client."""
        return ListVoicesOperation(self)

    def create_speech(self) -> "CreateSpeechOperation":
        """Bind the billed speech generation Query to this client."""
        return CreateSpeechOperation(self)

    def list_models(self) -> "ListModelsOperation":
        """List available ElevenLabs speech models and input limits."""
        return ListModelsOperation(self)

    def list_history_items(self) -> "ListHistoryItemsOperation":
        """List operational metadata for generated history items."""
        return ListHistoryItemsOperation(self)

    def get_history_item(self) -> "GetHistoryItemOperation":
        """Read one history item's operational metadata."""
        return GetHistoryItemOperation(self)

    def delete_history_item(self) -> "DeleteHistoryItemOperation":
        """Permanently delete one generated history item."""
        return DeleteHistoryItemOperation(self)

    def get_voice(self) -> "GetVoiceOperation":
        """Read one ElevenLabs voice ID and name."""
        return GetVoiceOperation(self)

    def edit_voice_metadata(self) -> "EditVoiceMetadataOperation":
        """Replace a voice name and optionally its description."""
        return EditVoiceMetadataOperation(self)

    def delete_voice(self) -> "DeleteVoiceOperation":
        """Permanently delete one ElevenLabs voice."""
        return DeleteVoiceOperation(self)

    def update_voice_settings(self) -> "UpdateVoiceSettingsOperation":
        """Replace the five generation settings for one voice."""
        return UpdateVoiceSettingsOperation(self)

    async def aclose(self) -> None:
        """Close the owned provider HTTP client after application shutdown."""
        await self.http_client.aclose()

    async def invoke_query(
        self,
        call: Call,
        operation: str,
        success: str,
        method: str,
        path: str,
        query: dict[str, str],
        payload: bytes | None,
        empty: Output,
        decode: Callable[[bytes], Output],
        *,
        has_not_found_branch: bool = False,
    ) -> QueryAttempt[Output]:
        """Send one request and classify its status before decoding its body."""
        response = await self._exchange(call, method, path, query, payload)
        if response.error == "credential":
            return _failed(operation, DEFECT, empty, FailureKind.AUTHENTICATION, _CREDENTIAL_MESSAGE)
        if response.error == "request":
            return _retry(operation, FailureKind.AVAILABILITY, "provider request failed", 0)
        transient = _transient_status(response.status)
        if transient:
            return _retry(operation, *transient, response.retry_after)
        if response.status == 404 and has_not_found_branch:
            return _failed(
                operation, "notFound", empty, FailureKind.NOT_FOUND, "provider did not find the resource"
            )
        if response.status != 200:
            return _failed(
                operation,
                PROVIDER_REJECTED,
                empty,
                FailureKind.PROVIDER_REJECTION,
                f"provider rejected the request with HTTP {response.status}",
            )
        if response.error == "too_large":
            return _failed(
                operation,
                INVALID_RESPONSE,
                empty,
                FailureKind.RESPONSE_TOO_LARGE,
                "provider response exceeded the configured limit",
            )
        if response.error:
            return _retry(operation, FailureKind.AVAILABILITY, "provider response was interrupted", 0)
        try:
            value = decode(response.body)
        except (ValueError, TypeError):
            return _failed(
                operation,
                INVALID_RESPONSE,
                empty,
                FailureKind.PROTOCOL,
                "provider returned an invalid response",
            )
        return QueryAttempt.branch_result(success, value, Receipt())

    async def _exchange(
        self,
        call: Call,
        method: str,
        path: str,
        query: dict[str, str] | None = None,
        payload: bytes | None = None,
        fields: dict[str, str] | None = None,
    ) -> "_Exchange":
        try:
            credentials = await self.credentials.resolve(call)
            key = credentials.api_key.reveal()
        except (ValueError, LookupError, OSError, ReauthorizationRequiredError):
            return _Exchange(error="credential")
        if not key or not is_header_safe_credential(key):
            return _Exchange(error="credential")
        endpoint = self.base_url + path
        if query:
            endpoint += "?" + urlencode(sorted(query.items()))
        headers = {
            "xi-api-key": key,
            "Accept": "audio/mpeg" if path.startswith("/v1/text-to-speech/") else "application/json",
        }
        if payload is not None:
            headers["Content-Type"] = "application/json"
        try:
            files = [(name, (None, value)) for name, value in fields.items()] if fields else None
            request = self.http_client.build_request(
                method, endpoint, content=payload, files=files, headers=headers
            )
            response, _ = await send_traced(self.http_client, request)
        except (ProviderTransportError, httpx.HTTPError, ValueError):
            return _Exchange(error="request")
        try:
            retry_after = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
            try:
                body = await read_bounded_body(response, self.max_response_bytes)
            except BodyTooLargeError:
                return _Exchange(response.status_code, b"", retry_after, "too_large")
            except ProviderTransportError:
                return _Exchange(response.status_code, b"", retry_after, "interrupted")
            return _Exchange(response.status_code, body, retry_after)
        finally:
            await response.aclose()


class ListVoicesOperation:
    """Retrieve one page of voices and the provider's continuation token."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("elevenlabs client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return manifest identity, branches, and retry defaults."""
        return LIST_VOICES_DEFINITION

    async def invoke(self, call: Call, input: ListVoicesInput) -> QueryAttempt[ListVoicesOutput]:
        """Validate the page request, list once, then select a branch or safe retry."""
        operation = LIST_VOICES_OPERATION_ID
        if (
            not isinstance(input, ListVoicesInput)
            or type(input.page_size) is not int
            or not 0 <= input.page_size <= _MAX_PAGE_SIZE
            or not isinstance(input.next_page_token, str)
            or "\r" in input.next_page_token
            or "\n" in input.next_page_token
        ):
            return _failed(
                operation, DEFECT, ListVoicesOutput(), FailureKind.VALIDATION, "page size or token is invalid"
            )
        query: dict[str, str] = {}
        if input.page_size > 0:
            query["page_size"] = str(input.page_size)
        if input.next_page_token:
            query["next_page_token"] = input.next_page_token
        return await self.client.invoke_query(
            call, operation, LISTED, "GET", "/v2/voices", query, None, ListVoicesOutput(), _decode_voices
        )


class CreateSpeechOperation:
    """Generate one billed MP3 audio result; each attempt may incur a charge."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("elevenlabs client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return manifest identity, branches, and the three-attempt billed retry policy."""
        return CREATE_SPEECH_DEFINITION

    async def invoke(self, call: Call, input: CreateSpeechInput) -> QueryAttempt[CreateSpeechOutput]:
        """Validate the voice and text, synthesize once, then select a branch or bounded retry."""
        operation = CREATE_SPEECH_OPERATION_ID
        if (
            not isinstance(input, CreateSpeechInput)
            or not isinstance(input.voice_id, str)
            or _VOICE_ID.fullmatch(input.voice_id) is None
            or not isinstance(input.text, str)
            or not input.text.strip()
            or not isinstance(input.model_id, str)
        ):
            return _failed(
                operation,
                DEFECT,
                CreateSpeechOutput(),
                FailureKind.VALIDATION,
                "voiceId and text are required",
            )
        payload = json.dumps(
            {"text": input.text, "model_id": input.model_id or DEFAULT_MODEL_ID}, separators=(",", ":")
        ).encode()
        return await self.client.invoke_query(
            call,
            operation,
            CREATED,
            "POST",
            "/v1/text-to-speech/" + input.voice_id,
            {"output_format": SPEECH_OUTPUT_FORMAT},
            payload,
            CreateSpeechOutput(),
            _decode_speech,
        )


def _decode_voices(body: bytes) -> ListVoicesOutput:
    document = json.loads(body)
    if not isinstance(document, dict):
        raise ValueError
    voices = document.get("voices")
    has_more = _optional(document, "has_more", False)
    next_page_token = _optional(document, "next_page_token", "")
    if not isinstance(voices, list) or not isinstance(has_more, bool) or not isinstance(next_page_token, str):
        raise ValueError
    return ListVoicesOutput(tuple(_decode_voice(voice) for voice in voices), has_more, next_page_token)


def _decode_voice(document: Any) -> Voice:
    if not isinstance(document, dict):
        raise ValueError
    voice_id = _optional(document, "voice_id", "")
    name = _optional(document, "name", "")
    if not isinstance(voice_id, str) or not voice_id or not isinstance(name, str):
        raise ValueError
    return Voice(voice_id, name)


def _optional(document: dict[str, Any], name: str, default: Any) -> Any:
    """Return a JSON field, treating absent or null like Go's zero value."""
    value = document.get(name)
    return default if value is None else value


def _decode_speech(body: bytes) -> CreateSpeechOutput:
    if not body:
        raise ValueError
    return CreateSpeechOutput(base64.b64encode(body).decode("ascii"), "audio/mpeg")


def _failed(
    operation: str, branch: str, value: Output, kind: FailureKind, message: str
) -> QueryAttempt[Output]:
    return QueryAttempt.branch_result(
        branch, value, Receipt(), Failure(kind, CONNECTOR_ID, operation, message)
    )


def _retry(operation: str, kind: FailureKind, message: str, after_seconds: float) -> QueryAttempt[Any]:
    return QueryAttempt.retry(Failure(kind, CONNECTOR_ID, operation, message), after_seconds)


Config.__doc__ = "ElevenLabs HTTP settings; zero or blank values use manifest defaults."
Credentials.__doc__ = "ElevenLabs API key, resolved anew for every provider attempt."


class ListModelsOperation:
    """List available ElevenLabs speech models and input limits."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated Query contract."""
        return LIST_MODELS_DEFINITION

    async def invoke(self, call: Call, input: ListModelsInput) -> QueryAttempt[ModelsList]:
        """Validate input and classify the provider response."""
        return await self.client.invoke_query(
            call, "listModels", "listed", "GET", "/v1/models", {}, None, ModelsList(), _model_catalog
        )


class ListHistoryItemsOperation:
    """List operational metadata for generated history items."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated Query contract."""
        return LIST_HISTORY_ITEMS_DEFINITION

    async def invoke(self, call: Call, input: ListHistoryItemsInput) -> QueryAttempt[HistoryItemsPage]:
        """Validate input and classify the provider response."""
        operation = "listHistoryItems"
        if (
            type(input.page_size) is not int
            or not 0 <= input.page_size <= 1000
            or any(
                value and not _VOICE_ID.fullmatch(value)
                for value in (input.start_after_history_item_id, input.voice_id, input.model_id)
            )
            or input.model_id
            and not input.source
            or input.source not in ("", "TTS", "STS", "Flows")
        ):
            return _failed(
                operation,
                DEFECT,
                HistoryItemsPage(),
                FailureKind.VALIDATION,
                "history page filters are invalid",
            )
        values = {
            "page_size": input.page_size,
            "start_after_history_item_id": input.start_after_history_item_id,
            "voice_id": input.voice_id,
            "model_id": input.model_id,
            "source": input.source,
        }
        query = {key: str(value) for key, value in values.items() if value}
        return await self.client.invoke_query(
            call, operation, "listed", "GET", "/v1/history", query, None, HistoryItemsPage(), _history_page
        )


class GetHistoryItemOperation:
    """Read one history item's operational metadata."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated Query contract."""
        return GET_HISTORY_ITEM_DEFINITION

    async def invoke(self, call: Call, input: HistoryItemIdentityInput) -> QueryAttempt[HistoryItemMetadata]:
        """Validate input and classify the provider response."""
        operation = "getHistoryItem"
        if not _VOICE_ID.fullmatch(input.history_item_id):
            return _failed(
                operation, DEFECT, HistoryItemMetadata(), FailureKind.VALIDATION, "history item ID is invalid"
            )

        def decode(body: bytes) -> HistoryItemMetadata:
            item = _history_metadata(json.loads(body))
            if item.history_item_id != input.history_item_id:
                raise ValueError
            return item

        return await self.client.invoke_query(
            call,
            operation,
            "found",
            "GET",
            f"/v1/history/{input.history_item_id}",
            {},
            None,
            HistoryItemMetadata(),
            decode,
            has_not_found_branch=True,
        )


class DeleteHistoryItemOperation:
    """Permanently delete one generated history item."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated Mutation contract."""
        return DELETE_HISTORY_ITEM_DEFINITION

    def idempotency_key(self, call_id: CallID, input: HistoryItemIdentityInput) -> IdempotencyKey:
        """Preserve one call identity across retries."""
        return IdempotencyKey(str(call_id))

    async def invoke(
        self, call: Call, input: HistoryItemIdentityInput
    ) -> MutationAttempt[DeletedHistoryItem]:
        """Validate input and classify the provider response."""
        operation = "deleteHistoryItem"
        if not _VOICE_ID.fullmatch(input.history_item_id):
            return _write_failure(
                operation, DEFECT, DeletedHistoryItem(), FailureKind.VALIDATION, "history item ID is invalid"
            )
        response = await self.client._exchange(call, "DELETE", f"/v1/history/{input.history_item_id}")
        return _write_result(
            operation,
            response,
            "deleted",
            DeletedHistoryItem(),
            DeletedHistoryItem(input.history_item_id, True),
            absent_is_success=True,
        )


class GetVoiceOperation:
    """Read one ElevenLabs voice ID and name."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated Query contract."""
        return GET_VOICE_DEFINITION

    async def invoke(self, call: Call, input: GetVoiceInput) -> QueryAttempt[Voice]:
        """Validate input and classify the provider response."""
        operation = "getVoice"
        if not _VOICE_ID.fullmatch(input.voice_id):
            return _failed(operation, DEFECT, Voice(), FailureKind.VALIDATION, "voiceId is invalid")
        return await self.client.invoke_query(
            call,
            operation,
            "found",
            "GET",
            f"/v1/voices/{input.voice_id}",
            {},
            None,
            Voice(),
            _voice_lookup,
            has_not_found_branch=True,
        )


class EditVoiceMetadataOperation:
    """Replace a voice name and optionally its description."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated Mutation contract."""
        return EDIT_VOICE_METADATA_DEFINITION

    def idempotency_key(self, call_id: CallID, input: EditVoiceMetadataInput) -> IdempotencyKey:
        """Preserve one call identity across retries."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: EditVoiceMetadataInput) -> MutationAttempt[EditedVoiceMetadata]:
        """Validate input and classify the provider response."""
        operation = "editVoiceMetadata"
        if (
            not _VOICE_ID.fullmatch(input.voice_id)
            or not input.name.strip()
            or not _valid_display_text(input.name, 256)
            or not _valid_display_text(input.description, 1000)
        ):
            return _write_failure(
                operation,
                DEFECT,
                EditedVoiceMetadata(),
                FailureKind.VALIDATION,
                "voice ID, name, or description is invalid",
            )
        fields = {"name": input.name}
        if input.description:
            fields["description"] = input.description
        response = await self.client._exchange(
            call, "POST", f"/v1/voices/{input.voice_id}/edit", fields=fields
        )
        return _write_result(
            operation,
            response,
            "edited",
            EditedVoiceMetadata(),
            EditedVoiceMetadata(input.voice_id, input.name),
        )


class DeleteVoiceOperation:
    """Permanently delete one ElevenLabs voice."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated Mutation contract."""
        return DELETE_VOICE_DEFINITION

    def idempotency_key(self, call_id: CallID, input: GetVoiceInput) -> IdempotencyKey:
        """Preserve one call identity across retries."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: GetVoiceInput) -> MutationAttempt[DeletedVoice]:
        """Validate input and classify the provider response."""
        operation = "deleteVoice"
        if not _VOICE_ID.fullmatch(input.voice_id):
            return _write_failure(
                operation, DEFECT, DeletedVoice(), FailureKind.VALIDATION, "voice ID is invalid"
            )
        response = await self.client._exchange(call, "DELETE", f"/v1/voices/{input.voice_id}")
        return _write_result(
            operation,
            response,
            "deleted",
            DeletedVoice(),
            DeletedVoice(input.voice_id, True),
            absent_is_success=True,
        )


class UpdateVoiceSettingsOperation:
    """Replace the five generation settings for one voice."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated Mutation contract."""
        return UPDATE_VOICE_SETTINGS_DEFINITION

    def idempotency_key(self, call_id: CallID, input: UpdateVoiceSettingsInput) -> IdempotencyKey:
        """Preserve one call identity across retries."""
        return IdempotencyKey(str(call_id))

    async def invoke(
        self, call: Call, input: UpdateVoiceSettingsInput
    ) -> MutationAttempt[UpdatedVoiceSettings]:
        """Validate input and classify the provider response."""
        operation = "updateVoiceSettings"
        if (
            not _VOICE_ID.fullmatch(input.voice_id)
            or not math.isfinite(input.speed)
            or input.speed <= 0
            or not all(0 <= value <= 1 for value in (input.stability, input.similarity_boost, input.style))
        ):
            return _write_failure(
                operation,
                DEFECT,
                UpdatedVoiceSettings(),
                FailureKind.VALIDATION,
                "voice ID or settings are invalid",
            )
        payload = json.dumps(
            {
                "stability": input.stability,
                "similarity_boost": input.similarity_boost,
                "style": input.style,
                "speed": input.speed,
                "use_speaker_boost": input.use_speaker_boost,
            },
            separators=(",", ":"),
        ).encode()
        response = await self.client._exchange(
            call, "POST", f"/v1/voices/{input.voice_id}/settings/edit", payload=payload
        )
        return _write_result(
            operation, response, "updated", UpdatedVoiceSettings(), UpdatedVoiceSettings(input.voice_id)
        )


@dataclass(frozen=True, slots=True)
class _Exchange:
    status: int = 0
    body: bytes = b""
    retry_after: float = 0
    error: str = ""


_REFUSALS = frozenset({400, 401, 403, 404, 411, 413, 414, 415, 422})


def _write_result(
    operation: str,
    response: _Exchange,
    branch: str,
    empty: Output,
    value: Output,
    *,
    absent_is_success: bool = False,
) -> MutationAttempt[Output]:
    transport_kind = FailureKind.AVAILABILITY if operation == "updateVoiceSettings" else FailureKind.TRANSPORT
    if response.error == "credential":
        return _write_failure(operation, DEFECT, empty, FailureKind.AUTHENTICATION, _CREDENTIAL_MESSAGE)
    if response.error == "request":
        return _write_retry(operation, transport_kind, "provider request failed")
    transient = _transient_status(response.status)
    if transient:
        return _write_retry(operation, *transient, response.retry_after)
    if response.status == 404 and absent_is_success:
        return MutationAttempt.branch_result(branch, value, Receipt())
    if response.status != 200:
        if _is_definite_refusal(response):
            if response.status == 404:
                return _write_failure(
                    operation, "notFound", empty, FailureKind.NOT_FOUND, "provider did not find the voice"
                )
            return _write_failure(
                operation,
                PROVIDER_REJECTED,
                empty,
                FailureKind.PROVIDER_REJECTION,
                f"ElevenLabs rejected HTTP {response.status}",
            )
        return _write_retry(
            operation, FailureKind.AVAILABILITY, "provider write outcome is unknown", response.retry_after
        )
    confirmation_delay = 0 if operation == "updateVoiceSettings" else response.retry_after
    if response.error == "too_large":
        return _write_retry(
            operation,
            FailureKind.RESPONSE_TOO_LARGE,
            "provider confirmation exceeded the configured limit",
            confirmation_delay,
        )
    if response.error:
        return _write_retry(operation, transport_kind, "provider response was interrupted")
    try:
        if _field(_object(json.loads(response.body)), "status") != "ok":
            raise ValueError
    except ValueError:
        return _write_retry(
            operation, FailureKind.PROTOCOL, "provider confirmation was unusable", confirmation_delay
        )
    return MutationAttempt.branch_result(branch, value, Receipt())


def _transient_status(status: int) -> tuple[FailureKind, str] | None:
    if status == 429:
        return FailureKind.RATE_LIMIT, "provider rate limited the request"
    if status == 408 or status >= 500:
        return FailureKind.AVAILABILITY, "provider is temporarily unavailable"
    return None


def _is_definite_refusal(response: _Exchange) -> bool:
    if response.error or response.status not in _REFUSALS:
        return False
    try:
        answer = _object(json.loads(response.body))
        status = _string(_field(answer, "status"))
        detail = _field(answer, "detail")
        if status == "ok":
            return False
        if isinstance(detail, str):
            return bool(detail.strip())
        details = _object(detail)
        return bool(_string(_field(details, "status")) and _string(_field(details, "message")))
    except ValueError:
        return False


def _object(value: object) -> dict[str, object]:
    if not isinstance(value, dict):
        raise ValueError
    return value


def _field(document: dict[str, object], name: str) -> object:
    return next((value for key, value in reversed(document.items()) if key.casefold() == name), None)


def _string(value: object) -> str:
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValueError
    return value


def _integer(value: object) -> int:
    if value is None:
        return 0
    if type(value) is not int or not -(1 << 63) <= value < 1 << 63:
        raise ValueError
    return value


def _model_catalog(body: bytes) -> ModelsList:
    values = json.loads(body)
    if not isinstance(values, list):
        raise ValueError
    models = []
    for value in values:
        document = _object(value)
        model_id = _string(_field(document, "model_id"))
        maximum = _integer(_field(document, "maximum_text_length_per_request"))
        supported = _field(document, "can_do_text_to_speech")
        if (
            not _VOICE_ID.fullmatch(model_id)
            or maximum < 0
            or supported is not None
            and not isinstance(supported, bool)
        ):
            raise ValueError
        models.append(ModelMetadata(model_id, _string(_field(document, "name")), bool(supported), maximum))
    return ModelsList(tuple(models))


def _history_metadata(value: object) -> HistoryItemMetadata:
    item = _object(value)
    history_id = _string(_field(item, "history_item_id"))
    date_unix = _integer(_field(item, "date_unix"))
    voice_id = _string(_field(item, "voice_id"))
    model_id = _string(_field(item, "model_id"))
    content_type = _string(_field(item, "content_type"))
    if (
        not _VOICE_ID.fullmatch(history_id)
        or date_unix <= 0
        or not content_type.strip()
        or voice_id
        and not _VOICE_ID.fullmatch(voice_id)
        or model_id
        and not _VOICE_ID.fullmatch(model_id)
    ):
        raise ValueError
    return HistoryItemMetadata(
        history_id, date_unix, voice_id, model_id, content_type, _string(_field(item, "source"))
    )


def _history_page(body: bytes) -> HistoryItemsPage:
    document = _object(json.loads(body))
    items = _field(document, "history")
    has_more = _field(document, "has_more")
    last_id = _string(_field(document, "last_history_item_id"))
    if (
        not isinstance(items, list)
        or not isinstance(has_more, bool)
        or has_more
        and not _VOICE_ID.fullmatch(last_id)
    ):
        raise ValueError
    return HistoryItemsPage(tuple(_history_metadata(item) for item in items), has_more, last_id)


def _voice_lookup(body: bytes) -> Voice:
    document = _object(json.loads(body))
    voice_id = _string(_field(document, "voice_id"))
    name = _string(_field(document, "name"))
    if not _VOICE_ID.fullmatch(voice_id) or not name:
        raise ValueError
    return Voice(voice_id, name)


def _valid_display_text(value: str, maximum: int) -> bool:
    if any(ord(character) < 32 or 127 <= ord(character) <= 159 for character in value):
        return False
    try:
        return len(value.encode()) <= maximum
    except UnicodeEncodeError:
        return False


def _write_failure(
    operation: str, branch: str, value: Output, kind: FailureKind, message: str
) -> MutationAttempt[Output]:
    return MutationAttempt.branch_result(
        branch, value, Receipt(), Failure(kind, "elevenlabs", operation, message)
    )


def _write_retry(
    operation: str, kind: FailureKind, message: str, delay: float = 0
) -> MutationAttempt[Output]:
    return MutationAttempt.retry(Failure(kind, "elevenlabs", operation, message), delay)
