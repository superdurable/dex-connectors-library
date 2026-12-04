# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, CREATE_DOCUMENT_DEFINITION, DELETE_DOCUMENT_DEFINITION, GET_DOCUMENT_DEFINITION, LIST_DOCUMENTS_DEFINITION, SEND_DOCUMENT_DEFINITION, UPDATE_DOCUMENT_DEFINITION
from ..models import CreateDocumentInput, DeleteDocumentInput, DocumentAction, DocumentPage, DocumentStatus, GetDocumentInput, ListDocumentsInput, SendDocumentInput, UpdateDocumentInput

class Connection:

    __slots__ = ('_get_document', '_list_documents', '_update_document', '_delete_document', '_create_document', '_send_document', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        get_document: Query[GetDocumentInput, DocumentStatus],
        list_documents: Query[ListDocumentsInput, DocumentPage],
        update_document: Mutation[UpdateDocumentInput, DocumentAction],
        delete_document: Mutation[DeleteDocumentInput, DocumentAction],
        create_document: Mutation[CreateDocumentInput, DocumentStatus],
        send_document: Mutation[SendDocumentInput, DocumentAction],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or get_document is None or list_documents is None or update_document is None or delete_document is None or create_document is None or send_document is None:
            raise ValueError("PandaDoc connection provider and operations are required")
        if get_document.definition().operation != GET_DOCUMENT_DEFINITION.operation:
            raise ValueError("PandaDoc connection operation identity differs")
        if list_documents.definition().operation != LIST_DOCUMENTS_DEFINITION.operation:
            raise ValueError("PandaDoc connection operation identity differs")
        if update_document.definition().operation != UPDATE_DOCUMENT_DEFINITION.operation:
            raise ValueError("PandaDoc connection operation identity differs")
        if delete_document.definition().operation != DELETE_DOCUMENT_DEFINITION.operation:
            raise ValueError("PandaDoc connection operation identity differs")
        if create_document.definition().operation != CREATE_DOCUMENT_DEFINITION.operation:
            raise ValueError("PandaDoc connection operation identity differs")
        if send_document.definition().operation != SEND_DOCUMENT_DEFINITION.operation:
            raise ValueError("PandaDoc connection operation identity differs")
        self.reference = reference
        self._get_document = get_document
        self._list_documents = list_documents
        self._update_document = update_document
        self._delete_document = delete_document
        self._create_document = create_document
        self._send_document = send_document
        self._client = client

    def get_document(self) -> Query[GetDocumentInput, DocumentStatus]:
        return self._get_document

    def list_documents(self) -> Query[ListDocumentsInput, DocumentPage]:
        return self._list_documents

    def update_document(self) -> Mutation[UpdateDocumentInput, DocumentAction]:
        return self._update_document

    def delete_document(self) -> Mutation[DeleteDocumentInput, DocumentAction]:
        return self._delete_document

    def create_document(self) -> Mutation[CreateDocumentInput, DocumentStatus]:
        return self._create_document

    def send_document(self) -> Mutation[SendDocumentInput, DocumentAction]:
        return self._send_document

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "pandadoc.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("PandaDoc connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.pandadoc.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("PandaDoc client is required")
    return Connection(reference, client.get_document(), client.list_documents(), client.update_document(), client.delete_document(), client.create_document(), client.send_document(), client)

setattr(new_connection, '__module__', 'dex_connectors.pandadoc.connection')


def new_connection_with_operations(
    get_document: Query[GetDocumentInput, DocumentStatus],
    list_documents: Query[ListDocumentsInput, DocumentPage],
    update_document: Mutation[UpdateDocumentInput, DocumentAction],
    delete_document: Mutation[DeleteDocumentInput, DocumentAction],
    create_document: Mutation[CreateDocumentInput, DocumentStatus],
    send_document: Mutation[SendDocumentInput, DocumentAction],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, get_document, list_documents, update_document, delete_document, create_document, send_document)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.pandadoc.connection')


class CredentialMaterialError(ValueError):
    "Stored PandaDoc credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("PandaDoc stored credential does not match the connector credential fields")
        if set(material) - set(('api_key',)):
            raise CredentialMaterialError("PandaDoc stored credential does not match the connector credential fields")
        api_key = material.get("api_key")
        if api_key is not None and not (isinstance(api_key, str)):
            raise CredentialMaterialError("PandaDoc credential api_key has an invalid type")
        if not api_key:
            raise CredentialMaterialError("PandaDoc credential api_key is required")
        return Credentials(SecretString(api_key))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("PandaDoc connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("PandaDoc project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("PandaDoc project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.pandadoc.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("PandaDoc configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("PandaDoc configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("PandaDoc configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("PandaDoc configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
