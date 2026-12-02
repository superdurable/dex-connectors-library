# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from dataclasses import dataclass, field as _dataclass_field
from typing import Any

def _replace_nil_slices(value: Any, depth: int) -> Any:
    if value is None:
        return ()
    if depth == 1:
        return tuple(value)
    return tuple(_replace_nil_slices(item, depth - 1) for item in value)


# StructuredOutput configures a JSON Schema response format for CreateRequest.
@dataclass(frozen=True, slots=True)
class StructuredOutput:
    # Name is the schema name sent to OpenAI.
    name: str = ''
    # Description optionally explains the schema to the model.
    description: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Schema is the JSON Schema sent to OpenAI.
    schema: dict[str, Any] | None = None
    # Strict requests exact schema adherence when true.
    strict: bool = False


setattr(StructuredOutput, '__module__', 'dex_connectors.openai.models')


# CreateRequest contains the provider request fields for create.
@dataclass(frozen=True, slots=True)
class CreateRequest:
    # Model is the OpenAI model ID for this response. Empty uses the connection's model.
    model: str = _dataclass_field(default='', metadata={'dex_json_name': 'Model', 'dex_json_omit_default': True})
    # Input specifies input for create request.
    input: Any = _dataclass_field(default=None, metadata={'dex_json_name': 'Input'})
    # Instructions specifies instructions for create request.
    instructions: str = _dataclass_field(default='', metadata={'dex_json_name': 'Instructions'})
    # StructuredOutput specifies structured output for create request.
    structured_output: StructuredOutput | None = _dataclass_field(default=None, metadata={'dex_json_name': 'StructuredOutput'})


setattr(CreateRequest, '__module__', 'dex_connectors.openai.models')


# Usage represents the connector's usage data.
@dataclass(frozen=True, slots=True)
class Usage:
    # InputTokens is the number of input tokens billed by the provider.
    input_tokens: int = _dataclass_field(default=0, metadata={'dex_json_name': 'inputTokens'})
    # CachedInputTokens is the cached subset of InputTokens.
    cached_input_tokens: int = _dataclass_field(default=0, metadata={'dex_json_name': 'cachedInputTokens'})
    # OutputTokens is the number of output tokens billed by the provider.
    output_tokens: int = _dataclass_field(default=0, metadata={'dex_json_name': 'outputTokens'})
    # ReasoningOutputTokens is the reasoning subset of OutputTokens.
    reasoning_output_tokens: int = _dataclass_field(default=0, metadata={'dex_json_name': 'reasoningOutputTokens'})
    # TotalTokens is the total number of billed tokens.
    total_tokens: int = _dataclass_field(default=0, metadata={'dex_json_name': 'totalTokens'})


setattr(Usage, '__module__', 'dex_connectors.openai.models')


# Response contains the normalized fields returned by the OpenAI Responses API.
@dataclass(frozen=True, slots=True)
class Response:
    # ID is the stable provider identifier.
    id: str = ''
    # Model is the model returned by OpenAI.
    model: str = ''
    # Status is the status returned by OpenAI.
    status: str = ''
    # OutputText is the output text returned by OpenAI.
    output_text: str = _dataclass_field(default='', metadata={'dex_json_name': 'outputText'})
    # Usage is the usage returned by OpenAI.
    usage: Usage = _dataclass_field(default_factory=Usage)


setattr(Response, '__module__', 'dex_connectors.openai.models')


# RetrieveRequest contains the provider request fields for retrieve.
@dataclass(frozen=True, slots=True)
class RetrieveRequest:
    # ResponseID is the OpenAI response identifier.
    response_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'ResponseID'})


setattr(RetrieveRequest, '__module__', 'dex_connectors.openai.models')


# DeleteResponseRequest identifies a stored response to remove.
@dataclass(frozen=True, slots=True)
class DeleteResponseRequest:
    # ResponseID is the ID shown on the response in the OpenAI Platform or returned by createResponse.
    response_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'responseId'})


setattr(DeleteResponseRequest, '__module__', 'dex_connectors.openai.models')


# DeletedResponse confirms removal of a stored response.
@dataclass(frozen=True, slots=True)
class DeletedResponse:
    # ID is the deleted response ID.
    id: str = ''
    # Deleted is true when the provider confirms removal.
    deleted: bool = False


setattr(DeletedResponse, '__module__', 'dex_connectors.openai.models')


# ConversationMessage is one initial message in a new conversation.
@dataclass(frozen=True, slots=True)
class ConversationMessage:
    # Type is always message.
    type: str = ''
    # Role is user, assistant, system, or developer.
    role: str = ''
    # Content is the text of the message.
    content: str = ''


setattr(ConversationMessage, '__module__', 'dex_connectors.openai.models')


# CreateConversationRequest supplies initial messages and up to sixteen metadata pairs.
@dataclass(frozen=True, slots=True)
class CreateConversationRequest:
    # Items are messages to store when creating the conversation.
    items: tuple[ConversationMessage, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})
    # Metadata is a set of non-secret labels used to organize conversations.
    metadata: dict[str, str] = _dataclass_field(default_factory=dict, metadata={'dex_json_omit_default': True})


setattr(CreateConversationRequest, '__module__', 'dex_connectors.openai.models')


# Conversation is the stable identity and metadata returned by OpenAI.
@dataclass(frozen=True, slots=True)
class Conversation:
    # ID is the provider conversation ID.
    id: str = ''
    # CreatedAt is the Unix timestamp in seconds.
    created_at: int = _dataclass_field(default=0, metadata={'dex_json_name': 'createdAt'})
    # Metadata is the provider's stored label map.
    metadata: dict[str, str] | None = None


setattr(Conversation, '__module__', 'dex_connectors.openai.models')


# ConversationIDRequest identifies a conversation.
@dataclass(frozen=True, slots=True)
class ConversationIDRequest:
    # ConversationID is the ID returned by createConversation or shown in the OpenAI Platform.
    conversation_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'conversationId'})


setattr(ConversationIDRequest, '__module__', 'dex_connectors.openai.models')


# UpdateConversationRequest replaces the metadata map of a conversation.
@dataclass(frozen=True, slots=True)
class UpdateConversationRequest:
    # ConversationID identifies the conversation.
    conversation_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'conversationId'})
    # Metadata is the complete replacement set of up to sixteen non-secret labels.
    metadata: dict[str, str] | None = None


setattr(UpdateConversationRequest, '__module__', 'dex_connectors.openai.models')


# ListFilesRequest selects one bounded page of stored files.
@dataclass(frozen=True, slots=True)
class ListFilesRequest:
    # Purpose filters files by their OpenAI purpose; blank lists all purposes.
    purpose: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # After is the previous page's last file ID; blank starts at the first page.
    after: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Limit is 1 through 100, or zero for 100 files.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListFilesRequest, '__module__', 'dex_connectors.openai.models')


# File contains safe metadata for a stored OpenAI file.
@dataclass(frozen=True, slots=True)
class File:
    # ID is the stable provider file ID.
    id: str = ''
    # Filename is the provider's file name.
    filename: str = ''
    # Purpose is the file's OpenAI purpose.
    purpose: str = ''
    # Bytes is the file size, when known.
    bytes: int | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # CreatedAt is the Unix timestamp in seconds.
    created_at: int = _dataclass_field(default=0, metadata={'dex_json_name': 'createdAt'})


setattr(File, '__module__', 'dex_connectors.openai.models')


# FilePage is one provider page of file metadata.
@dataclass(frozen=True, slots=True)
class FilePage:
    # Files contains metadata, never file contents.
    files: tuple[File, ...] = ()
    # HasMore indicates whether another page exists.
    has_more: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'hasMore'})
    # LastID is the cursor to pass as After for the next page.
    last_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'lastID'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'files', _replace_nil_slices(self.files, 1))


FilePage.__annotations__['files'] = tuple[File, ...] | None
FilePage.__dataclass_fields__['files'].type = tuple[File, ...] | None
setattr(FilePage, '__module__', 'dex_connectors.openai.models')


# FileIDRequest identifies one stored file.
@dataclass(frozen=True, slots=True)
class FileIDRequest:
    # FileID is returned by listFiles or shown in the OpenAI Platform Files page.
    file_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'fileId'})


setattr(FileIDRequest, '__module__', 'dex_connectors.openai.models')
