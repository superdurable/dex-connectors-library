# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable OpenAI read and write Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.openai import (
    Connection,
    Conversation,
    ConversationIDRequest,
    CreateConversationRequest,
    DeletedResponse,
    DeleteResponseRequest,
    FileIDRequest,
    FilePage,
    ListFilesRequest,
    UpdateConversationRequest,
    new_create_conversation_step,
    new_delete_conversation_step,
    new_delete_file_step,
    new_delete_response_step,
    new_list_files_step,
    new_retrieve_conversation_step,
    new_update_conversation_step,
)

CONNECTION_NAME = "openai-api"


# dex:group group-id:openai group-label:"OpenAI"
# dex:explanation text:"Return the deleted result."
class _DeleteResponseCompleted(dex.Step[MutationResult[DeletedResponse]]):
    def get_step_type(self) -> str:
        return "OpenAIDeleteResponseCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedResponse]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteResponseFlow(dex.Flow[DeleteResponseRequest]):
    """Delete a stored OpenAI response."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteResponseCompleted()
        self._operation = new_delete_response_step(
            step_type="OpenAIDeleteResponse",
            step_input_type=DeleteResponseRequest,
            annotations={
                "groupId": "openai",
                "groupLabel": "OpenAI",
                "explanation": "Delete a stored OpenAI response.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "OpenAIDeleteResponsePython"

    def get_steps(self) -> dex.StepList[DeleteResponseRequest]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:openai group-label:"OpenAI"
# dex:explanation text:"Return the created result."
class _CreateConversationCompleted(dex.Step[MutationResult[Conversation]]):
    def get_step_type(self) -> str:
        return "OpenAICreateConversationCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Conversation]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateConversationFlow(dex.Flow[CreateConversationRequest]):
    """Create an OpenAI conversation with optional messages and labels."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateConversationCompleted()
        self._operation = new_create_conversation_step(
            step_type="OpenAICreateConversation",
            step_input_type=CreateConversationRequest,
            annotations={
                "groupId": "openai",
                "groupLabel": "OpenAI",
                "explanation": "Create an OpenAI conversation with optional messages and labels.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "OpenAICreateConversationPython"

    def get_steps(self) -> dex.StepList[CreateConversationRequest]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:openai group-label:"OpenAI"
# dex:explanation text:"Return the found result."
class _RetrieveConversationCompleted(dex.Step[QueryResult[Conversation]]):
    def get_step_type(self) -> str:
        return "OpenAIRetrieveConversationCompleted"

    def execute(self, context: dex.Context, input: QueryResult[Conversation]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class RetrieveConversationFlow(dex.Flow[ConversationIDRequest]):
    """Read one stored OpenAI conversation."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _RetrieveConversationCompleted()
        self._operation = new_retrieve_conversation_step(
            step_type="OpenAIRetrieveConversation",
            step_input_type=ConversationIDRequest,
            annotations={
                "groupId": "openai",
                "groupLabel": "OpenAI",
                "explanation": "Read one stored OpenAI conversation.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "OpenAIRetrieveConversationPython"

    def get_steps(self) -> dex.StepList[ConversationIDRequest]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:openai group-label:"OpenAI"
# dex:explanation text:"Return the updated result."
class _UpdateConversationCompleted(dex.Step[MutationResult[Conversation]]):
    def get_step_type(self) -> str:
        return "OpenAIUpdateConversationCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Conversation]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateConversationFlow(dex.Flow[UpdateConversationRequest]):
    """Replace the labels on a stored OpenAI conversation."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateConversationCompleted()
        self._operation = new_update_conversation_step(
            step_type="OpenAIUpdateConversation",
            step_input_type=UpdateConversationRequest,
            annotations={
                "groupId": "openai",
                "groupLabel": "OpenAI",
                "explanation": "Replace the labels on a stored OpenAI conversation.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "OpenAIUpdateConversationPython"

    def get_steps(self) -> dex.StepList[UpdateConversationRequest]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:openai group-label:"OpenAI"
# dex:explanation text:"Return the deleted result."
class _DeleteConversationCompleted(dex.Step[MutationResult[DeletedResponse]]):
    def get_step_type(self) -> str:
        return "OpenAIDeleteConversationCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedResponse]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteConversationFlow(dex.Flow[ConversationIDRequest]):
    """Delete a stored OpenAI conversation."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteConversationCompleted()
        self._operation = new_delete_conversation_step(
            step_type="OpenAIDeleteConversation",
            step_input_type=ConversationIDRequest,
            annotations={
                "groupId": "openai",
                "groupLabel": "OpenAI",
                "explanation": "Delete a stored OpenAI conversation.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "OpenAIDeleteConversationPython"

    def get_steps(self) -> dex.StepList[ConversationIDRequest]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:openai group-label:"OpenAI"
# dex:explanation text:"Return the found result."
class _ListFilesCompleted(dex.Step[QueryResult[FilePage]]):
    def get_step_type(self) -> str:
        return "OpenAIListFilesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[FilePage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListFilesFlow(dex.Flow[ListFilesRequest]):
    """List one bounded page of OpenAI file metadata."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListFilesCompleted()
        self._operation = new_list_files_step(
            step_type="OpenAIListFiles",
            step_input_type=ListFilesRequest,
            annotations={
                "groupId": "openai",
                "groupLabel": "OpenAI",
                "explanation": "List one bounded page of OpenAI file metadata.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "OpenAIListFilesPython"

    def get_steps(self) -> dex.StepList[ListFilesRequest]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:openai group-label:"OpenAI"
# dex:explanation text:"Return the deleted result."
class _DeleteFileCompleted(dex.Step[MutationResult[DeletedResponse]]):
    def get_step_type(self) -> str:
        return "OpenAIDeleteFileCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedResponse]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteFileFlow(dex.Flow[FileIDRequest]):
    """Delete a stored OpenAI file."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteFileCompleted()
        self._operation = new_delete_file_step(
            step_type="OpenAIDeleteFile",
            step_input_type=FileIDRequest,
            annotations={
                "groupId": "openai",
                "groupLabel": "OpenAI",
                "explanation": "Delete a stored OpenAI file.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "OpenAIDeleteFilePython"

    def get_steps(self) -> dex.StepList[FileIDRequest]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
