# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString, CredentialRefreshDriver
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject
from dex_connectors.sdk.projectconfig.provider import RefreshingCredentialProvider
from dex_connectors.sdk.oauthtoken import ManifestCredentialRefreshDriver

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, CREATE_DOCUMENT_DEFINITION, DELETE_DOCUMENT_DEFINITION, GET_DOCUMENT_DEFINITION, LIST_DOCUMENTS_DEFINITION, LIST_DOCUMENT_DETAILS_DEFINITION, LIST_ROOT_COLLECTIONS_DEFINITION, PUT_DOCUMENT_DEFINITION, RUN_DOCUMENT_QUERY_DEFINITION
from .refresh import AUTHORIZATION, CREDENTIAL_FIELDS
from ..models import CollectionsPage, DocumentDetailsPage, DocumentsPage, FirestoreDocument, GetDocumentInput, ListDocumentsInput, ListRootCollectionsInput, QueriedDocuments, RunDocumentQueryInput, WriteDocumentInput

class Connection:

    __slots__ = ('_list_document_details', '_get_document', '_create_document', '_put_document', '_delete_document', '_run_document_query', '_list_root_collections', '_list_documents', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        list_document_details: Query[ListDocumentsInput, DocumentDetailsPage],
        get_document: Query[GetDocumentInput, FirestoreDocument],
        create_document: Mutation[WriteDocumentInput, FirestoreDocument],
        put_document: Mutation[WriteDocumentInput, FirestoreDocument],
        delete_document: Mutation[GetDocumentInput, FirestoreDocument],
        run_document_query: Query[RunDocumentQueryInput, QueriedDocuments],
        list_root_collections: Query[ListRootCollectionsInput, CollectionsPage],
        list_documents: Query[ListDocumentsInput, DocumentsPage],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or list_document_details is None or get_document is None or create_document is None or put_document is None or delete_document is None or run_document_query is None or list_root_collections is None or list_documents is None:
            raise ValueError("Cloud Firestore connection provider and operations are required")
        if list_document_details.definition().operation != LIST_DOCUMENT_DETAILS_DEFINITION.operation:
            raise ValueError("Cloud Firestore connection operation identity differs")
        if get_document.definition().operation != GET_DOCUMENT_DEFINITION.operation:
            raise ValueError("Cloud Firestore connection operation identity differs")
        if create_document.definition().operation != CREATE_DOCUMENT_DEFINITION.operation:
            raise ValueError("Cloud Firestore connection operation identity differs")
        if put_document.definition().operation != PUT_DOCUMENT_DEFINITION.operation:
            raise ValueError("Cloud Firestore connection operation identity differs")
        if delete_document.definition().operation != DELETE_DOCUMENT_DEFINITION.operation:
            raise ValueError("Cloud Firestore connection operation identity differs")
        if run_document_query.definition().operation != RUN_DOCUMENT_QUERY_DEFINITION.operation:
            raise ValueError("Cloud Firestore connection operation identity differs")
        if list_root_collections.definition().operation != LIST_ROOT_COLLECTIONS_DEFINITION.operation:
            raise ValueError("Cloud Firestore connection operation identity differs")
        if list_documents.definition().operation != LIST_DOCUMENTS_DEFINITION.operation:
            raise ValueError("Cloud Firestore connection operation identity differs")
        self.reference = reference
        self._list_document_details = list_document_details
        self._get_document = get_document
        self._create_document = create_document
        self._put_document = put_document
        self._delete_document = delete_document
        self._run_document_query = run_document_query
        self._list_root_collections = list_root_collections
        self._list_documents = list_documents
        self._client = client

    def list_document_details(self) -> Query[ListDocumentsInput, DocumentDetailsPage]:
        return self._list_document_details

    def get_document(self) -> Query[GetDocumentInput, FirestoreDocument]:
        return self._get_document

    def create_document(self) -> Mutation[WriteDocumentInput, FirestoreDocument]:
        return self._create_document

    def put_document(self) -> Mutation[WriteDocumentInput, FirestoreDocument]:
        return self._put_document

    def delete_document(self) -> Mutation[GetDocumentInput, FirestoreDocument]:
        return self._delete_document

    def run_document_query(self) -> Query[RunDocumentQueryInput, QueriedDocuments]:
        return self._run_document_query

    def list_root_collections(self) -> Query[ListRootCollectionsInput, CollectionsPage]:
        return self._list_root_collections

    def list_documents(self) -> Query[ListDocumentsInput, DocumentsPage]:
        return self._list_documents

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "google_firestore.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Cloud Firestore connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.google_firestore.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Cloud Firestore client is required")
    return Connection(reference, client.list_document_details(), client.get_document(), client.create_document(), client.put_document(), client.delete_document(), client.run_document_query(), client.list_root_collections(), client.list_documents(), client)

setattr(new_connection, '__module__', 'dex_connectors.google_firestore.connection')


def new_connection_with_operations(
    list_document_details: Query[ListDocumentsInput, DocumentDetailsPage],
    get_document: Query[GetDocumentInput, FirestoreDocument],
    create_document: Mutation[WriteDocumentInput, FirestoreDocument],
    put_document: Mutation[WriteDocumentInput, FirestoreDocument],
    delete_document: Mutation[GetDocumentInput, FirestoreDocument],
    run_document_query: Query[RunDocumentQueryInput, QueriedDocuments],
    list_root_collections: Query[ListRootCollectionsInput, CollectionsPage],
    list_documents: Query[ListDocumentsInput, DocumentsPage],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, list_document_details, get_document, create_document, put_document, delete_document, run_document_query, list_root_collections, list_documents)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.google_firestore.connection')


class CredentialMaterialError(ValueError):
    "Stored Cloud Firestore credential material fails the connector credential checks, so no retry can succeed."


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


def decode_credentials(material: dict[str, Any], *, shared: bool = False) -> Credentials:
    if not isinstance(material, dict):
        raise CredentialMaterialError("Cloud Firestore stored credential does not match the connector credential fields")
    if set(material) - set(('oauth_client_id', 'oauth_client_secret', 'access_token', 'refresh_token')):
        raise CredentialMaterialError("Cloud Firestore stored credential does not match the connector credential fields")
    is_shared = shared
    oauth_client_id = material.get("oauth_client_id")
    if oauth_client_id is not None and not (isinstance(oauth_client_id, str)):
        raise CredentialMaterialError("Cloud Firestore credential oauth_client_id has an invalid type")
    oauth_client_secret = material.get("oauth_client_secret")
    if oauth_client_secret is not None and not (isinstance(oauth_client_secret, str)):
        raise CredentialMaterialError("Cloud Firestore credential oauth_client_secret has an invalid type")
    access_token = material.get("access_token")
    if access_token is not None and not (isinstance(access_token, str)):
        raise CredentialMaterialError("Cloud Firestore credential access_token has an invalid type")
    refresh_token = material.get("refresh_token")
    if refresh_token is not None and not (isinstance(refresh_token, str)):
        raise CredentialMaterialError("Cloud Firestore credential refresh_token has an invalid type")
    if not oauth_client_id:
        raise CredentialMaterialError("Cloud Firestore credential oauth_client_id is required")
    if not oauth_client_secret and not is_shared:
        raise CredentialMaterialError("Cloud Firestore credential oauth_client_secret is required")
    if not access_token:
        raise CredentialMaterialError("Cloud Firestore credential access_token is required")
    if not refresh_token and not is_shared:
        raise CredentialMaterialError("Cloud Firestore credential refresh_token is required")
    return Credentials(oauth_client_id, SecretString(oauth_client_secret or ''), SecretString(access_token), SecretString(refresh_token or ''))


def decode_shared_credentials(material: dict[str, Any]) -> Credentials:
    return decode_credentials(material, shared=True)


def encode_credentials(credentials: Credentials) -> dict[str, Any]:
    material: dict[str, Any] = {}
    if credentials.oauth_client_id:
        material["oauth_client_id"] = credentials.oauth_client_id
    if credentials.oauth_client_secret.reveal():
        material["oauth_client_secret"] = credentials.oauth_client_secret.reveal()
    if credentials.access_token.reveal():
        material["access_token"] = credentials.access_token.reveal()
    if credentials.refresh_token.reveal():
        material["refresh_token"] = credentials.refresh_token.reveal()
    decode_credentials(material)
    return material


class _ProjectCredentialSource:
    def __init__(self, project: LoadedProject, key: ConnectionKey, http_client: httpx.AsyncClient, settings: dict[str, Any]) -> None:
        self.provider = RefreshingCredentialProvider(
            project.connections, key, decode_credentials, encode_credentials, decode_shared_credentials
        )
        self.driver = ManifestCredentialRefreshDriver[Credentials]("Cloud Firestore", AUTHORIZATION, CREDENTIAL_FIELDS, http_client, settings=settings)

    async def resolve(self, call: Call) -> Credentials:
        return await self.provider.resolve_with_refresh(call, self.driver)

    async def resolve_with_refresh(self, call: Call, driver: CredentialRefreshDriver[Credentials] | None = None) -> Credentials:
        return await self.provider.resolve_with_refresh(call, driver or self.driver)

    async def resolve_after_rejection(self, call: Call, driver: CredentialRefreshDriver[Credentials] | None = None) -> Credentials:
        return await self.provider.resolve_after_rejection(call, driver or self.driver)


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Cloud Firestore connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Cloud Firestore project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Cloud Firestore project connection provider differs")
    config = _decode_config(matching[0].configuration)
    http_client = http_client or httpx.AsyncClient()
    client = Client(config, _ProjectCredentialSource(project, key, http_client, matching[0].configuration), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.google_firestore.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Cloud Firestore configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Cloud Firestore configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Cloud Firestore configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Cloud Firestore configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
