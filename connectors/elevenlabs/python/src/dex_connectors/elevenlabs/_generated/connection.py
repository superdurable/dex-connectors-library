# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, CREATE_SPEECH_DEFINITION, DELETE_HISTORY_ITEM_DEFINITION, DELETE_VOICE_DEFINITION, EDIT_VOICE_METADATA_DEFINITION, GET_HISTORY_ITEM_DEFINITION, GET_VOICE_DEFINITION, LIST_HISTORY_ITEMS_DEFINITION, LIST_MODELS_DEFINITION, LIST_VOICES_DEFINITION, UPDATE_VOICE_SETTINGS_DEFINITION
from ..models import CreateSpeechInput, CreateSpeechOutput, DeletedHistoryItem, DeletedVoice, EditVoiceMetadataInput, EditedVoiceMetadata, GetVoiceInput, HistoryItemIdentityInput, HistoryItemMetadata, HistoryItemsPage, ListHistoryItemsInput, ListModelsInput, ListVoicesInput, ListVoicesOutput, ModelsList, UpdateVoiceSettingsInput, UpdatedVoiceSettings, Voice

class Connection:

    __slots__ = ('_list_voices', '_create_speech', '_list_models', '_list_history_items', '_get_history_item', '_delete_history_item', '_get_voice', '_edit_voice_metadata', '_delete_voice', '_update_voice_settings', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        list_voices: Query[ListVoicesInput, ListVoicesOutput],
        create_speech: Query[CreateSpeechInput, CreateSpeechOutput],
        list_models: Query[ListModelsInput, ModelsList],
        list_history_items: Query[ListHistoryItemsInput, HistoryItemsPage],
        get_history_item: Query[HistoryItemIdentityInput, HistoryItemMetadata],
        delete_history_item: Mutation[HistoryItemIdentityInput, DeletedHistoryItem],
        get_voice: Query[GetVoiceInput, Voice],
        edit_voice_metadata: Mutation[EditVoiceMetadataInput, EditedVoiceMetadata],
        delete_voice: Mutation[GetVoiceInput, DeletedVoice],
        update_voice_settings: Mutation[UpdateVoiceSettingsInput, UpdatedVoiceSettings],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or list_voices is None or create_speech is None or list_models is None or list_history_items is None or get_history_item is None or delete_history_item is None or get_voice is None or edit_voice_metadata is None or delete_voice is None or update_voice_settings is None:
            raise ValueError("ElevenLabs connection provider and operations are required")
        if list_voices.definition().operation != LIST_VOICES_DEFINITION.operation:
            raise ValueError("ElevenLabs connection operation identity differs")
        if create_speech.definition().operation != CREATE_SPEECH_DEFINITION.operation:
            raise ValueError("ElevenLabs connection operation identity differs")
        if list_models.definition().operation != LIST_MODELS_DEFINITION.operation:
            raise ValueError("ElevenLabs connection operation identity differs")
        if list_history_items.definition().operation != LIST_HISTORY_ITEMS_DEFINITION.operation:
            raise ValueError("ElevenLabs connection operation identity differs")
        if get_history_item.definition().operation != GET_HISTORY_ITEM_DEFINITION.operation:
            raise ValueError("ElevenLabs connection operation identity differs")
        if delete_history_item.definition().operation != DELETE_HISTORY_ITEM_DEFINITION.operation:
            raise ValueError("ElevenLabs connection operation identity differs")
        if get_voice.definition().operation != GET_VOICE_DEFINITION.operation:
            raise ValueError("ElevenLabs connection operation identity differs")
        if edit_voice_metadata.definition().operation != EDIT_VOICE_METADATA_DEFINITION.operation:
            raise ValueError("ElevenLabs connection operation identity differs")
        if delete_voice.definition().operation != DELETE_VOICE_DEFINITION.operation:
            raise ValueError("ElevenLabs connection operation identity differs")
        if update_voice_settings.definition().operation != UPDATE_VOICE_SETTINGS_DEFINITION.operation:
            raise ValueError("ElevenLabs connection operation identity differs")
        self.reference = reference
        self._list_voices = list_voices
        self._create_speech = create_speech
        self._list_models = list_models
        self._list_history_items = list_history_items
        self._get_history_item = get_history_item
        self._delete_history_item = delete_history_item
        self._get_voice = get_voice
        self._edit_voice_metadata = edit_voice_metadata
        self._delete_voice = delete_voice
        self._update_voice_settings = update_voice_settings
        self._client = client

    def list_voices(self) -> Query[ListVoicesInput, ListVoicesOutput]:
        return self._list_voices

    def create_speech(self) -> Query[CreateSpeechInput, CreateSpeechOutput]:
        return self._create_speech

    def list_models(self) -> Query[ListModelsInput, ModelsList]:
        return self._list_models

    def list_history_items(self) -> Query[ListHistoryItemsInput, HistoryItemsPage]:
        return self._list_history_items

    def get_history_item(self) -> Query[HistoryItemIdentityInput, HistoryItemMetadata]:
        return self._get_history_item

    def delete_history_item(self) -> Mutation[HistoryItemIdentityInput, DeletedHistoryItem]:
        return self._delete_history_item

    def get_voice(self) -> Query[GetVoiceInput, Voice]:
        return self._get_voice

    def edit_voice_metadata(self) -> Mutation[EditVoiceMetadataInput, EditedVoiceMetadata]:
        return self._edit_voice_metadata

    def delete_voice(self) -> Mutation[GetVoiceInput, DeletedVoice]:
        return self._delete_voice

    def update_voice_settings(self) -> Mutation[UpdateVoiceSettingsInput, UpdatedVoiceSettings]:
        return self._update_voice_settings

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "elevenlabs.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("ElevenLabs connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.elevenlabs.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("ElevenLabs client is required")
    return Connection(reference, client.list_voices(), client.create_speech(), client.list_models(), client.list_history_items(), client.get_history_item(), client.delete_history_item(), client.get_voice(), client.edit_voice_metadata(), client.delete_voice(), client.update_voice_settings(), client)

setattr(new_connection, '__module__', 'dex_connectors.elevenlabs.connection')


def new_connection_with_operations(
    list_voices: Query[ListVoicesInput, ListVoicesOutput],
    create_speech: Query[CreateSpeechInput, CreateSpeechOutput],
    list_models: Query[ListModelsInput, ModelsList],
    list_history_items: Query[ListHistoryItemsInput, HistoryItemsPage],
    get_history_item: Query[HistoryItemIdentityInput, HistoryItemMetadata],
    delete_history_item: Mutation[HistoryItemIdentityInput, DeletedHistoryItem],
    get_voice: Query[GetVoiceInput, Voice],
    edit_voice_metadata: Mutation[EditVoiceMetadataInput, EditedVoiceMetadata],
    delete_voice: Mutation[GetVoiceInput, DeletedVoice],
    update_voice_settings: Mutation[UpdateVoiceSettingsInput, UpdatedVoiceSettings],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, list_voices, create_speech, list_models, list_history_items, get_history_item, delete_history_item, get_voice, edit_voice_metadata, delete_voice, update_voice_settings)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.elevenlabs.connection')


class CredentialMaterialError(ValueError):
    "Stored ElevenLabs credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("ElevenLabs stored credential does not match the connector credential fields")
        if set(material) - set(('api_key',)):
            raise CredentialMaterialError("ElevenLabs stored credential does not match the connector credential fields")
        api_key = material.get("api_key")
        if api_key is not None and not (isinstance(api_key, str)):
            raise CredentialMaterialError("ElevenLabs credential api_key has an invalid type")
        if not api_key:
            raise CredentialMaterialError("ElevenLabs credential api_key is required")
        return Credentials(SecretString(api_key))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("ElevenLabs connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("ElevenLabs project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("ElevenLabs project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.elevenlabs.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("ElevenLabs configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("ElevenLabs configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("ElevenLabs configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("ElevenLabs configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
