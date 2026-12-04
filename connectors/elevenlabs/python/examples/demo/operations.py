# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable ElevenLabs read and write Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.elevenlabs import (
    Connection,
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
    ModelsList,
    UpdatedVoiceSettings,
    UpdateVoiceSettingsInput,
    Voice,
    new_delete_history_item_step,
    new_delete_voice_step,
    new_edit_voice_metadata_step,
    new_get_history_item_step,
    new_get_voice_step,
    new_list_history_items_step,
    new_list_models_step,
    new_update_voice_settings_step,
)

CONNECTION_NAME = "elevenlabs"


# dex:group group-id:elevenlabs group-label:"ElevenLabs"
# dex:explanation text:"Return the listed result."
class _ListModelsCompleted(dex.Step[QueryResult[ModelsList]]):
    def get_step_type(self) -> str:
        return "ElevenLabsListModelsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ModelsList]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListModelsFlow(dex.Flow[ListModelsInput]):
    """List available ElevenLabs speech models and input limits."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListModelsCompleted()
        self._operation = new_list_models_step(
            step_type="ElevenLabsListModels",
            step_input_type=ListModelsInput,
            annotations={
                "groupId": "elevenlabs",
                "groupLabel": "ElevenLabs",
                "explanation": "List available ElevenLabs speech models and input limits.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ElevenLabsListModelsPython"

    def get_steps(self) -> dex.StepList[ListModelsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:elevenlabs group-label:"ElevenLabs"
# dex:explanation text:"Return the listed result."
class _ListHistoryItemsCompleted(dex.Step[QueryResult[HistoryItemsPage]]):
    def get_step_type(self) -> str:
        return "ElevenLabsListHistoryItemsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[HistoryItemsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListHistoryItemsFlow(dex.Flow[ListHistoryItemsInput]):
    """List operational metadata for generated history items."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListHistoryItemsCompleted()
        self._operation = new_list_history_items_step(
            step_type="ElevenLabsListHistoryItems",
            step_input_type=ListHistoryItemsInput,
            annotations={
                "groupId": "elevenlabs",
                "groupLabel": "ElevenLabs",
                "explanation": "List operational metadata for generated history items.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ElevenLabsListHistoryItemsPython"

    def get_steps(self) -> dex.StepList[ListHistoryItemsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:elevenlabs group-label:"ElevenLabs"
# dex:explanation text:"Return the found result."
class _GetHistoryItemCompleted(dex.Step[QueryResult[HistoryItemMetadata]]):
    def get_step_type(self) -> str:
        return "ElevenLabsGetHistoryItemCompleted"

    def execute(self, context: dex.Context, input: QueryResult[HistoryItemMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetHistoryItemFlow(dex.Flow[HistoryItemIdentityInput]):
    """Read operational metadata for one history item."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetHistoryItemCompleted()
        self._operation = new_get_history_item_step(
            step_type="ElevenLabsGetHistoryItem",
            step_input_type=HistoryItemIdentityInput,
            annotations={
                "groupId": "elevenlabs",
                "groupLabel": "ElevenLabs",
                "explanation": "Read operational metadata for one history item.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ElevenLabsGetHistoryItemPython"

    def get_steps(self) -> dex.StepList[HistoryItemIdentityInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:elevenlabs group-label:"ElevenLabs"
# dex:explanation text:"Return the deleted result."
class _DeleteHistoryItemCompleted(dex.Step[MutationResult[DeletedHistoryItem]]):
    def get_step_type(self) -> str:
        return "ElevenLabsDeleteHistoryItemCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedHistoryItem]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteHistoryItemFlow(dex.Flow[HistoryItemIdentityInput]):
    """Permanently delete one generated history item."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteHistoryItemCompleted()
        self._operation = new_delete_history_item_step(
            step_type="ElevenLabsDeleteHistoryItem",
            step_input_type=HistoryItemIdentityInput,
            annotations={
                "groupId": "elevenlabs",
                "groupLabel": "ElevenLabs",
                "explanation": "Permanently delete one generated history item.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ElevenLabsDeleteHistoryItemPython"

    def get_steps(self) -> dex.StepList[HistoryItemIdentityInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:elevenlabs group-label:"ElevenLabs"
# dex:explanation text:"Return the found result."
class _GetVoiceCompleted(dex.Step[QueryResult[Voice]]):
    def get_step_type(self) -> str:
        return "ElevenLabsGetVoiceCompleted"

    def execute(self, context: dex.Context, input: QueryResult[Voice]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetVoiceFlow(dex.Flow[GetVoiceInput]):
    """Read one ElevenLabs voice ID and name."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetVoiceCompleted()
        self._operation = new_get_voice_step(
            step_type="ElevenLabsGetVoice",
            step_input_type=GetVoiceInput,
            annotations={
                "groupId": "elevenlabs",
                "groupLabel": "ElevenLabs",
                "explanation": "Read one ElevenLabs voice ID and name.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ElevenLabsGetVoicePython"

    def get_steps(self) -> dex.StepList[GetVoiceInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:elevenlabs group-label:"ElevenLabs"
# dex:explanation text:"Return the edited result."
class _EditVoiceMetadataCompleted(dex.Step[MutationResult[EditedVoiceMetadata]]):
    def get_step_type(self) -> str:
        return "ElevenLabsEditVoiceMetadataCompleted"

    def execute(self, context: dex.Context, input: MutationResult[EditedVoiceMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class EditVoiceMetadataFlow(dex.Flow[EditVoiceMetadataInput]):
    """Replace a voice name and optionally its description."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _EditVoiceMetadataCompleted()
        self._operation = new_edit_voice_metadata_step(
            step_type="ElevenLabsEditVoiceMetadata",
            step_input_type=EditVoiceMetadataInput,
            annotations={
                "groupId": "elevenlabs",
                "groupLabel": "ElevenLabs",
                "explanation": "Replace a voice name and optionally its description.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            edited=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ElevenLabsEditVoiceMetadataPython"

    def get_steps(self) -> dex.StepList[EditVoiceMetadataInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:elevenlabs group-label:"ElevenLabs"
# dex:explanation text:"Return the deleted result."
class _DeleteVoiceCompleted(dex.Step[MutationResult[DeletedVoice]]):
    def get_step_type(self) -> str:
        return "ElevenLabsDeleteVoiceCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedVoice]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteVoiceFlow(dex.Flow[GetVoiceInput]):
    """Permanently delete one ElevenLabs voice."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteVoiceCompleted()
        self._operation = new_delete_voice_step(
            step_type="ElevenLabsDeleteVoice",
            step_input_type=GetVoiceInput,
            annotations={
                "groupId": "elevenlabs",
                "groupLabel": "ElevenLabs",
                "explanation": "Permanently delete one ElevenLabs voice.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ElevenLabsDeleteVoicePython"

    def get_steps(self) -> dex.StepList[GetVoiceInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:elevenlabs group-label:"ElevenLabs"
# dex:explanation text:"Return the updated result."
class _UpdateVoiceSettingsCompleted(dex.Step[MutationResult[UpdatedVoiceSettings]]):
    def get_step_type(self) -> str:
        return "ElevenLabsUpdateVoiceSettingsCompleted"

    def execute(self, context: dex.Context, input: MutationResult[UpdatedVoiceSettings]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateVoiceSettingsFlow(dex.Flow[UpdateVoiceSettingsInput]):
    """Replace the five generation settings for one voice."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateVoiceSettingsCompleted()
        self._operation = new_update_voice_settings_step(
            step_type="ElevenLabsUpdateVoiceSettings",
            step_input_type=UpdateVoiceSettingsInput,
            annotations={
                "groupId": "elevenlabs",
                "groupLabel": "ElevenLabs",
                "explanation": "Replace the five generation settings for one voice.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ElevenLabsUpdateVoiceSettingsPython"

    def get_steps(self) -> dex.StepList[UpdateVoiceSettingsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
