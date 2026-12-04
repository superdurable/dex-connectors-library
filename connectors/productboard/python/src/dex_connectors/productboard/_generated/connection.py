# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, ARCHIVE_NOTE_DEFINITION, CREATE_FEATURE_DEFINITION, CREATE_TEXT_NOTE_DEFINITION, DELETE_FEATURE_DEFINITION, DELETE_NOTE_DEFINITION, GET_FEATURE_DEFINITION, GET_NOTE_DEFINITION, LIST_FEATURES_DEFINITION, LIST_NOTES_DEFINITION, RENAME_FEATURE_DEFINITION, RENAME_NOTE_DEFINITION
from ..models import ArchiveNoteInput, ArchivedNote, CreateFeatureInput, CreateTextNoteInput, DeleteFeatureInput, DeleteNoteInput, DeletedFeature, DeletedNote, FeatureMetadata, FeaturesPage, GetFeatureInput, GetNoteInput, ListFeaturesInput, ListNotesInput, NoteMetadata, NotesPage, RenameFeatureInput, RenameNoteInput, RenamedNote

class Connection:

    __slots__ = ('_list_features', '_get_feature', '_create_feature', '_rename_feature', '_delete_feature', '_list_notes', '_get_note', '_create_text_note', '_rename_note', '_archive_note', '_delete_note', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        list_features: Query[ListFeaturesInput, FeaturesPage],
        get_feature: Query[GetFeatureInput, FeatureMetadata],
        create_feature: Mutation[CreateFeatureInput, FeatureMetadata],
        rename_feature: Mutation[RenameFeatureInput, FeatureMetadata],
        delete_feature: Mutation[DeleteFeatureInput, DeletedFeature],
        list_notes: Query[ListNotesInput, NotesPage],
        get_note: Query[GetNoteInput, NoteMetadata],
        create_text_note: Mutation[CreateTextNoteInput, NoteMetadata],
        rename_note: Mutation[RenameNoteInput, RenamedNote],
        archive_note: Mutation[ArchiveNoteInput, ArchivedNote],
        delete_note: Mutation[DeleteNoteInput, DeletedNote],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or list_features is None or get_feature is None or create_feature is None or rename_feature is None or delete_feature is None or list_notes is None or get_note is None or create_text_note is None or rename_note is None or archive_note is None or delete_note is None:
            raise ValueError("Productboard connection provider and operations are required")
        if list_features.definition().operation != LIST_FEATURES_DEFINITION.operation:
            raise ValueError("Productboard connection operation identity differs")
        if get_feature.definition().operation != GET_FEATURE_DEFINITION.operation:
            raise ValueError("Productboard connection operation identity differs")
        if create_feature.definition().operation != CREATE_FEATURE_DEFINITION.operation:
            raise ValueError("Productboard connection operation identity differs")
        if rename_feature.definition().operation != RENAME_FEATURE_DEFINITION.operation:
            raise ValueError("Productboard connection operation identity differs")
        if delete_feature.definition().operation != DELETE_FEATURE_DEFINITION.operation:
            raise ValueError("Productboard connection operation identity differs")
        if list_notes.definition().operation != LIST_NOTES_DEFINITION.operation:
            raise ValueError("Productboard connection operation identity differs")
        if get_note.definition().operation != GET_NOTE_DEFINITION.operation:
            raise ValueError("Productboard connection operation identity differs")
        if create_text_note.definition().operation != CREATE_TEXT_NOTE_DEFINITION.operation:
            raise ValueError("Productboard connection operation identity differs")
        if rename_note.definition().operation != RENAME_NOTE_DEFINITION.operation:
            raise ValueError("Productboard connection operation identity differs")
        if archive_note.definition().operation != ARCHIVE_NOTE_DEFINITION.operation:
            raise ValueError("Productboard connection operation identity differs")
        if delete_note.definition().operation != DELETE_NOTE_DEFINITION.operation:
            raise ValueError("Productboard connection operation identity differs")
        self.reference = reference
        self._list_features = list_features
        self._get_feature = get_feature
        self._create_feature = create_feature
        self._rename_feature = rename_feature
        self._delete_feature = delete_feature
        self._list_notes = list_notes
        self._get_note = get_note
        self._create_text_note = create_text_note
        self._rename_note = rename_note
        self._archive_note = archive_note
        self._delete_note = delete_note
        self._client = client

    def list_features(self) -> Query[ListFeaturesInput, FeaturesPage]:
        return self._list_features

    def get_feature(self) -> Query[GetFeatureInput, FeatureMetadata]:
        return self._get_feature

    def create_feature(self) -> Mutation[CreateFeatureInput, FeatureMetadata]:
        return self._create_feature

    def rename_feature(self) -> Mutation[RenameFeatureInput, FeatureMetadata]:
        return self._rename_feature

    def delete_feature(self) -> Mutation[DeleteFeatureInput, DeletedFeature]:
        return self._delete_feature

    def list_notes(self) -> Query[ListNotesInput, NotesPage]:
        return self._list_notes

    def get_note(self) -> Query[GetNoteInput, NoteMetadata]:
        return self._get_note

    def create_text_note(self) -> Mutation[CreateTextNoteInput, NoteMetadata]:
        return self._create_text_note

    def rename_note(self) -> Mutation[RenameNoteInput, RenamedNote]:
        return self._rename_note

    def archive_note(self) -> Mutation[ArchiveNoteInput, ArchivedNote]:
        return self._archive_note

    def delete_note(self) -> Mutation[DeleteNoteInput, DeletedNote]:
        return self._delete_note

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "productboard.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Productboard connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.productboard.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Productboard client is required")
    return Connection(reference, client.list_features(), client.get_feature(), client.create_feature(), client.rename_feature(), client.delete_feature(), client.list_notes(), client.get_note(), client.create_text_note(), client.rename_note(), client.archive_note(), client.delete_note(), client)

setattr(new_connection, '__module__', 'dex_connectors.productboard.connection')


def new_connection_with_operations(
    list_features: Query[ListFeaturesInput, FeaturesPage],
    get_feature: Query[GetFeatureInput, FeatureMetadata],
    create_feature: Mutation[CreateFeatureInput, FeatureMetadata],
    rename_feature: Mutation[RenameFeatureInput, FeatureMetadata],
    delete_feature: Mutation[DeleteFeatureInput, DeletedFeature],
    list_notes: Query[ListNotesInput, NotesPage],
    get_note: Query[GetNoteInput, NoteMetadata],
    create_text_note: Mutation[CreateTextNoteInput, NoteMetadata],
    rename_note: Mutation[RenameNoteInput, RenamedNote],
    archive_note: Mutation[ArchiveNoteInput, ArchivedNote],
    delete_note: Mutation[DeleteNoteInput, DeletedNote],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, list_features, get_feature, create_feature, rename_feature, delete_feature, list_notes, get_note, create_text_note, rename_note, archive_note, delete_note)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.productboard.connection')


class CredentialMaterialError(ValueError):
    "Stored Productboard credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("Productboard stored credential does not match the connector credential fields")
        if set(material) - set(('api_token',)):
            raise CredentialMaterialError("Productboard stored credential does not match the connector credential fields")
        api_token = material.get("api_token")
        if api_token is not None and not (isinstance(api_token, str)):
            raise CredentialMaterialError("Productboard credential api_token has an invalid type")
        if not api_token:
            raise CredentialMaterialError("Productboard credential api_token is required")
        return Credentials(SecretString(api_token))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Productboard connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Productboard project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Productboard project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.productboard.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Productboard configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Productboard configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Productboard configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Productboard configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
