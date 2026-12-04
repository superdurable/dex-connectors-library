# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import timedelta

from dex_connectors.sdk import (
    BranchDefinition,
    MutationDefinition,
    OperationRef,
    QueryDefinition,
    RepeatOnUnknown,
    RetryPolicy,
    StepDefaults,
    default_connector_step_execute_retry_policy,
)

CONNECTOR_ID = "elevenlabs"
PROVIDER = "elevenlabs"
LIST_VOICES_OPERATION_ID = "listVoices"
CREATE_SPEECH_OPERATION_ID = "createSpeech"
LIST_MODELS_OPERATION_ID = "listModels"
LIST_HISTORY_ITEMS_OPERATION_ID = "listHistoryItems"
GET_HISTORY_ITEM_OPERATION_ID = "getHistoryItem"
DELETE_HISTORY_ITEM_OPERATION_ID = "deleteHistoryItem"
GET_VOICE_OPERATION_ID = "getVoice"
EDIT_VOICE_METADATA_OPERATION_ID = "editVoiceMetadata"
DELETE_VOICE_OPERATION_ID = "deleteVoice"
UPDATE_VOICE_SETTINGS_OPERATION_ID = "updateVoiceSettings"
CREATED = "created"
DEFECT = "defect"
DELETED = "deleted"
EDITED = "edited"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
UPDATED = "updated"

LIST_VOICES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_VOICES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "ElevenLabs returned the requested result.", False),
        BranchDefinition(PROVIDER_REJECTED, "The provider conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "The provider returned malformed or oversized data.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_SPEECH_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, CREATE_SPEECH_OPERATION_ID),
    (
        BranchDefinition(CREATED, "ElevenLabs returned the requested result.", False),
        BranchDefinition(PROVIDER_REJECTED, "The provider conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "The provider returned malformed or oversized data.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=150),
        1,
        execute_retry=RetryPolicy(timedelta(seconds=2), 2, timedelta(seconds=30), 3, timedelta(seconds=300)),
    ),
)

LIST_MODELS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_MODELS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "ElevenLabs returned available models.", False),
        BranchDefinition(PROVIDER_REJECTED, "ElevenLabs rejected model listing.", True),
        BranchDefinition(INVALID_RESPONSE, "ElevenLabs returned invalid model data.", True),
        BranchDefinition(DEFECT, "Credentials are unavailable or invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_HISTORY_ITEMS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_HISTORY_ITEMS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "ElevenLabs returned a history page.", False),
        BranchDefinition(PROVIDER_REJECTED, "ElevenLabs rejected history listing.", True),
        BranchDefinition(INVALID_RESPONSE, "ElevenLabs returned invalid history data.", True),
        BranchDefinition(DEFECT, "History filters or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_HISTORY_ITEM_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_HISTORY_ITEM_OPERATION_ID),
    (
        BranchDefinition(FOUND, "ElevenLabs returned the generated item.", False),
        BranchDefinition(NOT_FOUND, "The generated item is unavailable.", True),
        BranchDefinition(PROVIDER_REJECTED, "ElevenLabs rejected item retrieval.", True),
        BranchDefinition(INVALID_RESPONSE, "ElevenLabs returned invalid item data.", True),
        BranchDefinition(DEFECT, "History item ID or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

DELETE_HISTORY_ITEM_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_HISTORY_ITEM_OPERATION_ID),
    (
        BranchDefinition(DELETED, "The generated item is absent.", False),
        BranchDefinition(PROVIDER_REJECTED, "ElevenLabs rejected deletion.", True),
        BranchDefinition(INVALID_RESPONSE, "ElevenLabs returned an invalid deletion confirmation.", True),
        BranchDefinition(DEFECT, "History item ID or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

GET_VOICE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_VOICE_OPERATION_ID),
    (
        BranchDefinition(FOUND, "ElevenLabs returned the requested voice.", False),
        BranchDefinition(NOT_FOUND, "The voice does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "ElevenLabs conclusively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "ElevenLabs returned malformed or oversized voice data.", True),
        BranchDefinition(DEFECT, "Local voice ID or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

EDIT_VOICE_METADATA_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, EDIT_VOICE_METADATA_OPERATION_ID),
    (
        BranchDefinition(EDITED, "ElevenLabs accepted the voice metadata edit.", False),
        BranchDefinition(NOT_FOUND, "The voice is unavailable.", True),
        BranchDefinition(PROVIDER_REJECTED, "ElevenLabs rejected the metadata edit.", True),
        BranchDefinition(INVALID_RESPONSE, "ElevenLabs returned an invalid edit confirmation.", True),
        BranchDefinition(DEFECT, "Voice ID and metadata or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_VOICE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_VOICE_OPERATION_ID),
    (
        BranchDefinition(DELETED, "The voice is absent.", False),
        BranchDefinition(PROVIDER_REJECTED, "ElevenLabs rejected voice deletion.", True),
        BranchDefinition(INVALID_RESPONSE, "ElevenLabs returned an invalid deletion confirmation.", True),
        BranchDefinition(DEFECT, "Voice ID or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UPDATE_VOICE_SETTINGS_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_VOICE_SETTINGS_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "ElevenLabs confirmed the voice settings replacement.", False),
        BranchDefinition(NOT_FOUND, "The voice does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "ElevenLabs conclusively rejected the settings.", True),
        BranchDefinition(DEFECT, "Local settings or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)
