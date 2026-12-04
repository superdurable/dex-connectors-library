# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import CreateSpeechInput, CreateSpeechOutput, DeletedHistoryItem, DeletedVoice, EditVoiceMetadataInput, EditedVoiceMetadata, GetVoiceInput, HistoryItemIdentityInput, HistoryItemMetadata, HistoryItemsPage, ListHistoryItemsInput, ListModelsInput, ListVoicesInput, ListVoicesOutput, ModelMetadata, ModelsList, UpdateVoiceSettingsInput, UpdatedVoiceSettings, Voice
from .definitions import CONNECTOR_ID, CREATED, CREATE_SPEECH_DEFINITION, DEFECT, DELETED, DELETE_HISTORY_ITEM_DEFINITION, DELETE_VOICE_DEFINITION, EDITED, EDIT_VOICE_METADATA_DEFINITION, FOUND, GET_HISTORY_ITEM_DEFINITION, GET_VOICE_DEFINITION, INVALID_RESPONSE, LISTED, LIST_HISTORY_ITEMS_DEFINITION, LIST_MODELS_DEFINITION, LIST_VOICES_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, UPDATED, UPDATE_VOICE_SETTINGS_DEFINITION

def list_voices_listed(value: ListVoicesOutput, failure: Failure | None = None) -> Case[ListVoicesOutput]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_voices_listed, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def list_voices_provider_rejected(value: ListVoicesOutput, failure: Failure | None = None) -> Case[ListVoicesOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_voices_provider_rejected, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def list_voices_invalid_response(value: ListVoicesOutput, failure: Failure | None = None) -> Case[ListVoicesOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_voices_invalid_response, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def list_voices_defect(value: ListVoicesOutput, failure: Failure | None = None) -> Case[ListVoicesOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_voices_defect, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def list_voices_retry(failure: Failure, after_seconds: float = 0) -> Case[ListVoicesOutput]:
    return Case.retry(failure, after_seconds)

setattr(list_voices_retry, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def list_voices_listed_default() -> Case[ListVoicesOutput]:
    return Case.branch_result(LISTED, ListVoicesOutput(voices=(Voice(voice_id='voice_meridian', name='Meridian Narrator'),), has_more=False))

setattr(list_voices_listed_default, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def create_speech_created(value: CreateSpeechOutput, failure: Failure | None = None) -> Case[CreateSpeechOutput]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_speech_created, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def create_speech_provider_rejected(value: CreateSpeechOutput, failure: Failure | None = None) -> Case[CreateSpeechOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_speech_provider_rejected, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def create_speech_invalid_response(value: CreateSpeechOutput, failure: Failure | None = None) -> Case[CreateSpeechOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(create_speech_invalid_response, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def create_speech_defect(value: CreateSpeechOutput, failure: Failure | None = None) -> Case[CreateSpeechOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_speech_defect, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def create_speech_retry(failure: Failure, after_seconds: float = 0) -> Case[CreateSpeechOutput]:
    return Case.retry(failure, after_seconds)

setattr(create_speech_retry, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def create_speech_created_default() -> Case[CreateSpeechOutput]:
    return Case.branch_result(CREATED, CreateSpeechOutput(audio_base64='SUQz', content_type='audio/mpeg'))

setattr(create_speech_created_default, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def list_models_listed(value: ModelsList, failure: Failure | None = None) -> Case[ModelsList]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_models_listed, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def list_models_provider_rejected(value: ModelsList, failure: Failure | None = None) -> Case[ModelsList]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_models_provider_rejected, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def list_models_invalid_response(value: ModelsList, failure: Failure | None = None) -> Case[ModelsList]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_models_invalid_response, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def list_models_defect(value: ModelsList, failure: Failure | None = None) -> Case[ModelsList]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_models_defect, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def list_models_retry(failure: Failure, after_seconds: float = 0) -> Case[ModelsList]:
    return Case.retry(failure, after_seconds)

setattr(list_models_retry, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def list_models_sample_models() -> Case[ModelsList]:
    return Case.branch_result(LISTED, ModelsList(models=(ModelMetadata(model_id='eleven_multilingual_v2', name='Multilingual v2', can_do_text_to_speech=True, maximum_text_length_per_request=5000),)))

setattr(list_models_sample_models, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def list_history_items_listed(value: HistoryItemsPage, failure: Failure | None = None) -> Case[HistoryItemsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_history_items_listed, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def list_history_items_provider_rejected(value: HistoryItemsPage, failure: Failure | None = None) -> Case[HistoryItemsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_history_items_provider_rejected, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def list_history_items_invalid_response(value: HistoryItemsPage, failure: Failure | None = None) -> Case[HistoryItemsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_history_items_invalid_response, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def list_history_items_defect(value: HistoryItemsPage, failure: Failure | None = None) -> Case[HistoryItemsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_history_items_defect, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def list_history_items_retry(failure: Failure, after_seconds: float = 0) -> Case[HistoryItemsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_history_items_retry, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def list_history_items_history_page() -> Case[HistoryItemsPage]:
    return Case.branch_result(LISTED, HistoryItemsPage(items=(HistoryItemMetadata(history_item_id='history_meridian', date_unix=1714650306, voice_id='voice_meridian', model_id='eleven_multilingual_v2', content_type='audio/mpeg', source='TTS'),), has_more=False))

setattr(list_history_items_history_page, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def get_history_item_found(value: HistoryItemMetadata, failure: Failure | None = None) -> Case[HistoryItemMetadata]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_history_item_found, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def get_history_item_not_found(value: HistoryItemMetadata, failure: Failure | None = None) -> Case[HistoryItemMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_history_item_not_found, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def get_history_item_provider_rejected(value: HistoryItemMetadata, failure: Failure | None = None) -> Case[HistoryItemMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_history_item_provider_rejected, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def get_history_item_invalid_response(value: HistoryItemMetadata, failure: Failure | None = None) -> Case[HistoryItemMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_history_item_invalid_response, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def get_history_item_defect(value: HistoryItemMetadata, failure: Failure | None = None) -> Case[HistoryItemMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_history_item_defect, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def get_history_item_retry(failure: Failure, after_seconds: float = 0) -> Case[HistoryItemMetadata]:
    return Case.retry(failure, after_seconds)

setattr(get_history_item_retry, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def get_history_item_history_item() -> Case[HistoryItemMetadata]:
    return Case.branch_result(FOUND, HistoryItemMetadata(history_item_id='history_meridian', date_unix=1714650306, voice_id='voice_meridian', model_id='eleven_multilingual_v2', content_type='audio/mpeg', source='TTS'))

setattr(get_history_item_history_item, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def delete_history_item_deleted(value: DeletedHistoryItem, failure: Failure | None = None) -> Case[DeletedHistoryItem]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_history_item_deleted, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def delete_history_item_provider_rejected(value: DeletedHistoryItem, failure: Failure | None = None) -> Case[DeletedHistoryItem]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_history_item_provider_rejected, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def delete_history_item_invalid_response(value: DeletedHistoryItem, failure: Failure | None = None) -> Case[DeletedHistoryItem]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_history_item_invalid_response, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def delete_history_item_defect(value: DeletedHistoryItem, failure: Failure | None = None) -> Case[DeletedHistoryItem]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_history_item_defect, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def delete_history_item_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedHistoryItem]:
    return Case.retry(failure, after_seconds)

setattr(delete_history_item_retry, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def delete_history_item_history_deleted() -> Case[DeletedHistoryItem]:
    return Case.branch_result(DELETED, DeletedHistoryItem(history_item_id='history_meridian', deleted=True))

setattr(delete_history_item_history_deleted, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def get_voice_found(value: Voice, failure: Failure | None = None) -> Case[Voice]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_voice_found, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def get_voice_not_found(value: Voice, failure: Failure | None = None) -> Case[Voice]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_voice_not_found, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def get_voice_provider_rejected(value: Voice, failure: Failure | None = None) -> Case[Voice]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_voice_provider_rejected, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def get_voice_invalid_response(value: Voice, failure: Failure | None = None) -> Case[Voice]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_voice_invalid_response, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def get_voice_defect(value: Voice, failure: Failure | None = None) -> Case[Voice]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_voice_defect, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def get_voice_retry(failure: Failure, after_seconds: float = 0) -> Case[Voice]:
    return Case.retry(failure, after_seconds)

setattr(get_voice_retry, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def get_voice_found_default() -> Case[Voice]:
    return Case.branch_result(FOUND, Voice(voice_id='voice_meridian', name='Meridian Narrator'))

setattr(get_voice_found_default, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def edit_voice_metadata_edited(value: EditedVoiceMetadata, failure: Failure | None = None) -> Case[EditedVoiceMetadata]:
    return Case.branch_result(EDITED, value, failure)

setattr(edit_voice_metadata_edited, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def edit_voice_metadata_not_found(value: EditedVoiceMetadata, failure: Failure | None = None) -> Case[EditedVoiceMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(edit_voice_metadata_not_found, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def edit_voice_metadata_provider_rejected(value: EditedVoiceMetadata, failure: Failure | None = None) -> Case[EditedVoiceMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(edit_voice_metadata_provider_rejected, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def edit_voice_metadata_invalid_response(value: EditedVoiceMetadata, failure: Failure | None = None) -> Case[EditedVoiceMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(edit_voice_metadata_invalid_response, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def edit_voice_metadata_defect(value: EditedVoiceMetadata, failure: Failure | None = None) -> Case[EditedVoiceMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(edit_voice_metadata_defect, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def edit_voice_metadata_retry(failure: Failure, after_seconds: float = 0) -> Case[EditedVoiceMetadata]:
    return Case.retry(failure, after_seconds)

setattr(edit_voice_metadata_retry, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def edit_voice_metadata_metadata_edited() -> Case[EditedVoiceMetadata]:
    return Case.branch_result(EDITED, EditedVoiceMetadata(voice_id='voice_meridian', name='Meridian Narrator'))

setattr(edit_voice_metadata_metadata_edited, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def delete_voice_deleted(value: DeletedVoice, failure: Failure | None = None) -> Case[DeletedVoice]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_voice_deleted, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def delete_voice_provider_rejected(value: DeletedVoice, failure: Failure | None = None) -> Case[DeletedVoice]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_voice_provider_rejected, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def delete_voice_invalid_response(value: DeletedVoice, failure: Failure | None = None) -> Case[DeletedVoice]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_voice_invalid_response, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def delete_voice_defect(value: DeletedVoice, failure: Failure | None = None) -> Case[DeletedVoice]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_voice_defect, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def delete_voice_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedVoice]:
    return Case.retry(failure, after_seconds)

setattr(delete_voice_retry, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def delete_voice_voice_deleted() -> Case[DeletedVoice]:
    return Case.branch_result(DELETED, DeletedVoice(voice_id='voice_meridian', deleted=True))

setattr(delete_voice_voice_deleted, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def update_voice_settings_updated(value: UpdatedVoiceSettings, failure: Failure | None = None) -> Case[UpdatedVoiceSettings]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_voice_settings_updated, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def update_voice_settings_not_found(value: UpdatedVoiceSettings, failure: Failure | None = None) -> Case[UpdatedVoiceSettings]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_voice_settings_not_found, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def update_voice_settings_provider_rejected(value: UpdatedVoiceSettings, failure: Failure | None = None) -> Case[UpdatedVoiceSettings]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_voice_settings_provider_rejected, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def update_voice_settings_defect(value: UpdatedVoiceSettings, failure: Failure | None = None) -> Case[UpdatedVoiceSettings]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_voice_settings_defect, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def update_voice_settings_retry(failure: Failure, after_seconds: float = 0) -> Case[UpdatedVoiceSettings]:
    return Case.retry(failure, after_seconds)

setattr(update_voice_settings_retry, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

def update_voice_settings_updated_default() -> Case[UpdatedVoiceSettings]:
    return Case.branch_result(UPDATED, UpdatedVoiceSettings(voice_id='voice_meridian'))

setattr(update_voice_settings_updated_default, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")


class Mock:

    def __init__(self, connection_name: str = "elevenlabs") -> None:
        self.list_voices_script: Query[ListVoicesInput, ListVoicesOutput] = Query(LIST_VOICES_DEFINITION)
        self.list_voices_script.default(list_voices_listed_default())
        self.create_speech_script: Query[CreateSpeechInput, CreateSpeechOutput] = Query(CREATE_SPEECH_DEFINITION)
        self.create_speech_script.default(create_speech_created_default())
        self.list_models_script: Query[ListModelsInput, ModelsList] = Query(LIST_MODELS_DEFINITION)
        self.list_models_script.default(list_models_sample_models())
        self.list_history_items_script: Query[ListHistoryItemsInput, HistoryItemsPage] = Query(LIST_HISTORY_ITEMS_DEFINITION)
        self.list_history_items_script.default(list_history_items_history_page())
        self.get_history_item_script: Query[HistoryItemIdentityInput, HistoryItemMetadata] = Query(GET_HISTORY_ITEM_DEFINITION)
        self.get_history_item_script.default(get_history_item_history_item())
        self.delete_history_item_script: Mutation[HistoryItemIdentityInput, DeletedHistoryItem] = Mutation(DELETE_HISTORY_ITEM_DEFINITION)
        self.delete_history_item_script.default(delete_history_item_history_deleted())
        self.get_voice_script: Query[GetVoiceInput, Voice] = Query(GET_VOICE_DEFINITION)
        self.get_voice_script.default(get_voice_found_default())
        self.edit_voice_metadata_script: Mutation[EditVoiceMetadataInput, EditedVoiceMetadata] = Mutation(EDIT_VOICE_METADATA_DEFINITION)
        self.edit_voice_metadata_script.default(edit_voice_metadata_metadata_edited())
        self.delete_voice_script: Mutation[GetVoiceInput, DeletedVoice] = Mutation(DELETE_VOICE_DEFINITION)
        self.delete_voice_script.default(delete_voice_voice_deleted())
        self.update_voice_settings_script: Mutation[UpdateVoiceSettingsInput, UpdatedVoiceSettings] = Mutation(UPDATE_VOICE_SETTINGS_DEFINITION)
        self.update_voice_settings_script.default(update_voice_settings_updated_default())
        self._connection = new_connection_with_operations(
            list_voices=self.list_voices_script,
            create_speech=self.create_speech_script,
            list_models=self.list_models_script,
            list_history_items=self.list_history_items_script,
            get_history_item=self.get_history_item_script,
            delete_history_item=self.delete_history_item_script,
            get_voice=self.get_voice_script,
            edit_voice_metadata=self.edit_voice_metadata_script,
            delete_voice=self.delete_voice_script,
            update_voice_settings=self.update_voice_settings_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.elevenlabs.elevenlabsmock")

__all__ = [
    "Mock",
    "list_voices_listed",
    "list_voices_provider_rejected",
    "list_voices_invalid_response",
    "list_voices_defect",
    "list_voices_retry",
    "list_voices_listed_default",
    "create_speech_created",
    "create_speech_provider_rejected",
    "create_speech_invalid_response",
    "create_speech_defect",
    "create_speech_retry",
    "create_speech_created_default",
    "list_models_listed",
    "list_models_provider_rejected",
    "list_models_invalid_response",
    "list_models_defect",
    "list_models_retry",
    "list_models_sample_models",
    "list_history_items_listed",
    "list_history_items_provider_rejected",
    "list_history_items_invalid_response",
    "list_history_items_defect",
    "list_history_items_retry",
    "list_history_items_history_page",
    "get_history_item_found",
    "get_history_item_not_found",
    "get_history_item_provider_rejected",
    "get_history_item_invalid_response",
    "get_history_item_defect",
    "get_history_item_retry",
    "get_history_item_history_item",
    "delete_history_item_deleted",
    "delete_history_item_provider_rejected",
    "delete_history_item_invalid_response",
    "delete_history_item_defect",
    "delete_history_item_retry",
    "delete_history_item_history_deleted",
    "get_voice_found",
    "get_voice_not_found",
    "get_voice_provider_rejected",
    "get_voice_invalid_response",
    "get_voice_defect",
    "get_voice_retry",
    "get_voice_found_default",
    "edit_voice_metadata_edited",
    "edit_voice_metadata_not_found",
    "edit_voice_metadata_provider_rejected",
    "edit_voice_metadata_invalid_response",
    "edit_voice_metadata_defect",
    "edit_voice_metadata_retry",
    "edit_voice_metadata_metadata_edited",
    "delete_voice_deleted",
    "delete_voice_provider_rejected",
    "delete_voice_invalid_response",
    "delete_voice_defect",
    "delete_voice_retry",
    "delete_voice_voice_deleted",
    "update_voice_settings_updated",
    "update_voice_settings_not_found",
    "update_voice_settings_provider_rejected",
    "update_voice_settings_defect",
    "update_voice_settings_retry",
    "update_voice_settings_updated_default",
]
