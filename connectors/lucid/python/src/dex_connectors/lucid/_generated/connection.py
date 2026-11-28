# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, GET_DOCUMENT_DEFINITION, LIST_DOCUMENTS_DEFINITION, SEARCH_DOCUMENTS_DEFINITION
from ..models import DocumentDetails, DocumentsPage, GetDocumentInput, ListDocumentsInput, SearchDocumentsInput

class Connection:

    __slots__ = ('_list_documents', '_get_document', '_search_documents', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        list_documents: Query[ListDocumentsInput, DocumentsPage],
        get_document: Query[GetDocumentInput, DocumentDetails],
        search_documents: Query[SearchDocumentsInput, DocumentsPage],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or list_documents is None or get_document is None or search_documents is None:
            raise ValueError("Lucid connection provider and operations are required")
        if list_documents.definition().operation != LIST_DOCUMENTS_DEFINITION.operation:
            raise ValueError("Lucid connection operation identity differs")
        if get_document.definition().operation != GET_DOCUMENT_DEFINITION.operation:
            raise ValueError("Lucid connection operation identity differs")
        if search_documents.definition().operation != SEARCH_DOCUMENTS_DEFINITION.operation:
            raise ValueError("Lucid connection operation identity differs")
        self.reference = reference
        self._list_documents = list_documents
        self._get_document = get_document
        self._search_documents = search_documents
        self._client = client

    def list_documents(self) -> Query[ListDocumentsInput, DocumentsPage]:
        return self._list_documents

    def get_document(self) -> Query[GetDocumentInput, DocumentDetails]:
        return self._get_document

    def search_documents(self) -> Query[SearchDocumentsInput, DocumentsPage]:
        return self._search_documents

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "lucid.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Lucid connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.lucid.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Lucid client is required")
    return Connection(reference, client.list_documents(), client.get_document(), client.search_documents(), client)

setattr(new_connection, '__module__', 'dex_connectors.lucid.connection')


def new_connection_with_operations(
    list_documents: Query[ListDocumentsInput, DocumentsPage],
    get_document: Query[GetDocumentInput, DocumentDetails],
    search_documents: Query[SearchDocumentsInput, DocumentsPage],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, list_documents, get_document, search_documents)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.lucid.connection')


class CredentialMaterialError(ValueError):
    "Stored Lucid credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("Lucid stored credential does not match the connector credential fields")
        if set(material) - set(('api_key',)):
            raise CredentialMaterialError("Lucid stored credential does not match the connector credential fields")
        api_key = material.get("api_key")
        if api_key is not None and not (isinstance(api_key, str)):
            raise CredentialMaterialError("Lucid credential api_key has an invalid type")
        if not api_key:
            raise CredentialMaterialError("Lucid credential api_key is required")
        return Credentials(SecretString(api_key))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Lucid connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Lucid project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Lucid project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.lucid.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Lucid configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Lucid configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Lucid configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Lucid configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
