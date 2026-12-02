# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, CREATE_CONVERSATION_DEFINITION, CREATE_RESPONSE_DEFINITION, DELETE_CONVERSATION_DEFINITION, DELETE_FILE_DEFINITION, DELETE_RESPONSE_DEFINITION, LIST_FILES_DEFINITION, RETRIEVE_CONVERSATION_DEFINITION, RETRIEVE_RESPONSE_DEFINITION, UPDATE_CONVERSATION_DEFINITION
from ..models import Conversation, ConversationIDRequest, CreateConversationRequest, CreateRequest, DeleteResponseRequest, DeletedResponse, FileIDRequest, FilePage, ListFilesRequest, Response, RetrieveRequest, UpdateConversationRequest

class Connection:

    __slots__ = ('_create_response', '_retrieve_response', '_delete_response', '_create_conversation', '_retrieve_conversation', '_update_conversation', '_delete_conversation', '_list_files', '_delete_file', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        create_response: Mutation[CreateRequest, Response],
        retrieve_response: Query[RetrieveRequest, Response],
        delete_response: Mutation[DeleteResponseRequest, DeletedResponse],
        create_conversation: Mutation[CreateConversationRequest, Conversation],
        retrieve_conversation: Query[ConversationIDRequest, Conversation],
        update_conversation: Mutation[UpdateConversationRequest, Conversation],
        delete_conversation: Mutation[ConversationIDRequest, DeletedResponse],
        list_files: Query[ListFilesRequest, FilePage],
        delete_file: Mutation[FileIDRequest, DeletedResponse],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or create_response is None or retrieve_response is None or delete_response is None or create_conversation is None or retrieve_conversation is None or update_conversation is None or delete_conversation is None or list_files is None or delete_file is None:
            raise ValueError("OpenAI connection provider and operations are required")
        if create_response.definition().operation != CREATE_RESPONSE_DEFINITION.operation:
            raise ValueError("OpenAI connection operation identity differs")
        if retrieve_response.definition().operation != RETRIEVE_RESPONSE_DEFINITION.operation:
            raise ValueError("OpenAI connection operation identity differs")
        if delete_response.definition().operation != DELETE_RESPONSE_DEFINITION.operation:
            raise ValueError("OpenAI connection operation identity differs")
        if create_conversation.definition().operation != CREATE_CONVERSATION_DEFINITION.operation:
            raise ValueError("OpenAI connection operation identity differs")
        if retrieve_conversation.definition().operation != RETRIEVE_CONVERSATION_DEFINITION.operation:
            raise ValueError("OpenAI connection operation identity differs")
        if update_conversation.definition().operation != UPDATE_CONVERSATION_DEFINITION.operation:
            raise ValueError("OpenAI connection operation identity differs")
        if delete_conversation.definition().operation != DELETE_CONVERSATION_DEFINITION.operation:
            raise ValueError("OpenAI connection operation identity differs")
        if list_files.definition().operation != LIST_FILES_DEFINITION.operation:
            raise ValueError("OpenAI connection operation identity differs")
        if delete_file.definition().operation != DELETE_FILE_DEFINITION.operation:
            raise ValueError("OpenAI connection operation identity differs")
        self.reference = reference
        self._create_response = create_response
        self._retrieve_response = retrieve_response
        self._delete_response = delete_response
        self._create_conversation = create_conversation
        self._retrieve_conversation = retrieve_conversation
        self._update_conversation = update_conversation
        self._delete_conversation = delete_conversation
        self._list_files = list_files
        self._delete_file = delete_file
        self._client = client

    def create_response(self) -> Mutation[CreateRequest, Response]:
        return self._create_response

    def retrieve_response(self) -> Query[RetrieveRequest, Response]:
        return self._retrieve_response

    def delete_response(self) -> Mutation[DeleteResponseRequest, DeletedResponse]:
        return self._delete_response

    def create_conversation(self) -> Mutation[CreateConversationRequest, Conversation]:
        return self._create_conversation

    def retrieve_conversation(self) -> Query[ConversationIDRequest, Conversation]:
        return self._retrieve_conversation

    def update_conversation(self) -> Mutation[UpdateConversationRequest, Conversation]:
        return self._update_conversation

    def delete_conversation(self) -> Mutation[ConversationIDRequest, DeletedResponse]:
        return self._delete_conversation

    def list_files(self) -> Query[ListFilesRequest, FilePage]:
        return self._list_files

    def delete_file(self) -> Mutation[FileIDRequest, DeletedResponse]:
        return self._delete_file

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "openai.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("OpenAI connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.openai.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("OpenAI client is required")
    return Connection(reference, client.create_response(), client.retrieve_response(), client.delete_response(), client.create_conversation(), client.retrieve_conversation(), client.update_conversation(), client.delete_conversation(), client.list_files(), client.delete_file(), client)

setattr(new_connection, '__module__', 'dex_connectors.openai.connection')


def new_connection_with_operations(
    create_response: Mutation[CreateRequest, Response],
    retrieve_response: Query[RetrieveRequest, Response],
    delete_response: Mutation[DeleteResponseRequest, DeletedResponse],
    create_conversation: Mutation[CreateConversationRequest, Conversation],
    retrieve_conversation: Query[ConversationIDRequest, Conversation],
    update_conversation: Mutation[UpdateConversationRequest, Conversation],
    delete_conversation: Mutation[ConversationIDRequest, DeletedResponse],
    list_files: Query[ListFilesRequest, FilePage],
    delete_file: Mutation[FileIDRequest, DeletedResponse],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, create_response, retrieve_response, delete_response, create_conversation, retrieve_conversation, update_conversation, delete_conversation, list_files, delete_file)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.openai.connection')


class CredentialMaterialError(ValueError):
    "Stored OpenAI credential material fails the connector credential checks, so no retry can succeed."


def is_credential_material_error(error: BaseException) -> bool:
    """Report malformed stored credential material, also behind the SDK provider's decoding ValueError."""
    if isinstance(error, CredentialMaterialError):
        return True
    # Only the SDK decoding wrapper qualifies; other errors may be transient.
    return (
        type(error) is ValueError
        and str(error) in {'project credential decoding failed', 'shared project credential decoding failed'}
        and isinstance(error.__context__, CredentialMaterialError)
    )


class _ProjectCredentialSource:

    def __init__(self, project: LoadedProject, key: ConnectionKey) -> None:
        self.project = project
        self.key = key

    async def resolve(self, call: Call) -> Credentials:
        material = await self.project.resolve_credential(self.key, str(call.id))
        if not isinstance(material, dict):
            raise CredentialMaterialError("OpenAI stored credential does not match the connector credential fields")
        if set(material) - set(('api_key',)):
            raise CredentialMaterialError("OpenAI stored credential does not match the connector credential fields")
        api_key = material.get("api_key")
        if api_key is not None and not (isinstance(api_key, str)):
            raise CredentialMaterialError("OpenAI credential api_key has an invalid type")
        if not api_key:
            raise CredentialMaterialError("OpenAI credential api_key is required")
        return Credentials(SecretString(api_key))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("OpenAI connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("OpenAI project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("OpenAI project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.openai.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"model", "endpoint", "maxResponseBytes", "maxSseEventBytes"}:
        raise ValueError("OpenAI configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "model" in value:
        model = value["model"]
        if not (isinstance(model, str)):
            raise ValueError("OpenAI configuration model has an invalid type")
        config_arguments['model'] = model
    if "endpoint" in value:
        endpoint = value["endpoint"]
        if not (isinstance(endpoint, str)):
            raise ValueError("OpenAI configuration endpoint has an invalid type")
        config_arguments['endpoint'] = endpoint
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("OpenAI configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    if "maxSseEventBytes" in value:
        max_sse_event_bytes = value["maxSseEventBytes"]
        if not (type(max_sse_event_bytes) is int):
            raise ValueError("OpenAI configuration maxSseEventBytes has an invalid type")
        config_arguments['max_sse_event_bytes'] = max_sse_event_bytes
    return Config(**config_arguments)
