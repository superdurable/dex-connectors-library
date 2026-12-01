# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""List message metadata or redact and delete a disposable Twilio message."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.twilio_messaging import (
    Connection,
    DeletedMessage,
    DeleteMessageInput,
    ListMessagesInput,
    Message,
    MessagePage,
    RedactMessageInput,
    new_delete_message_step,
    new_list_messages_step,
    new_redact_message_step,
)

CONNECTION_NAME = "twilio-messaging"


# dex:group group-id:twilio-messages group-label:"Twilio Messages"
# dex:explanation text:"Return one page of message metadata."
class _CompleteMessageList(dex.Step[QueryResult[MessagePage]]):
    def execute(self, context: dex.Context, input: QueryResult[MessagePage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


# dex:group group-id:twilio-messages group-label:"Twilio Messages"
# dex:explanation text:"Return the SID of the deleted message."
class _CompleteMessageDeletion(dex.Step[MutationResult[DeletedMessage]]):
    def execute(self, context: dex.Context, input: MutationResult[DeletedMessage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


def _delete_redacted_message(result: MutationResult[Message]) -> DeleteMessageInput:
    return DeleteMessageInput(result.value.sid)


class MessageListFlow(dex.Flow[ListMessagesInput]):
    """Return one page of message metadata from the configured account."""

    def __init__(self, connection: Connection) -> None:
        """Bind the message list Query to the static connection."""
        self.complete = _CompleteMessageList()
        self.list_messages = new_list_messages_step(
            step_type="ListTwilioExampleMessages",
            step_input_type=ListMessagesInput,
            annotations={
                "groupId": "twilio-messages",
                "groupLabel": "Twilio Messages",
                "explanation": "Read a filtered page of message metadata.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self.complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable list Flow identity."""
        return "TwilioMessageListPython"

    def get_steps(self) -> dex.StepList[ListMessagesInput]:
        """Register list and completion Steps."""
        return dex.StepList.start_step(self.list_messages).other_steps(self.complete)


class MessageMaintenanceFlow(dex.Flow[RedactMessageInput]):
    """Redact and delete a disposable message identified by its SID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the redaction and deletion Steps to the static connection."""
        self.complete = _CompleteMessageDeletion()
        self.delete = new_delete_message_step(
            step_type="DeleteTwilioExampleMessage",
            step_input_type=MutationResult[Message],
            annotations={
                "groupId": "twilio-messages",
                "groupLabel": "Twilio Messages",
                "explanation": "Delete the message after confirming redaction.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=_delete_redacted_message,
            deleted=self.complete,
        )
        self.redact = new_redact_message_step(
            step_type="RedactTwilioExampleMessage",
            step_input_type=RedactMessageInput,
            annotations={
                "groupId": "twilio-messages",
                "groupLabel": "Twilio Messages",
                "explanation": "Replace the disposable message body with empty text.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            redacted=self.delete,
        )

    def get_flow_type(self) -> str:
        """Return the stable maintenance Flow identity."""
        return "TwilioMessageMaintenancePython"

    def get_steps(self) -> dex.StepList[RedactMessageInput]:
        """Register redaction, deletion, and completion Steps."""
        return dex.StepList.start_step(self.redact).other_steps(self.delete, self.complete)
