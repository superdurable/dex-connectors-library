# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Front read and write Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.front import (
    CommentsPage,
    Connection,
    Contact,
    ContactsPage,
    DirectoryPage,
    GetContactInput,
    GetMessageInput,
    ListContactsInput,
    ListConversationCommentsInput,
    ListConversationMessagesInput,
    ListInboxesInput,
    ListTagsInput,
    ListTeammatesInput,
    Message,
    MessagesPage,
    SendNewMessageInput,
    SentMessage,
    new_get_contact_step,
    new_get_message_step,
    new_list_contacts_step,
    new_list_conversation_comments_step,
    new_list_conversation_messages_step,
    new_list_inboxes_step,
    new_list_tags_step,
    new_list_teammates_step,
    new_send_new_message_step,
)

CONNECTION_NAME = "front-support"


# dex:group group-id:front group-label:"Front"
# dex:explanation text:"Return the found result."
class _GetContactCompleted(dex.Step[QueryResult[Contact]]):
    def get_step_type(self) -> str:
        return "FrontGetContactCompleted"

    def execute(self, context: dex.Context, input: QueryResult[Contact]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetContactFlow(dex.Flow[GetContactInput]):
    """Read one Front contact by its contact ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetContactCompleted()
        self._operation = new_get_contact_step(
            step_type="FrontGetContact",
            step_input_type=GetContactInput,
            annotations={
                "groupId": "front",
                "groupLabel": "Front",
                "explanation": "Read one Front contact by its contact ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "FrontGetContactPython"

    def get_steps(self) -> dex.StepList[GetContactInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:front group-label:"Front"
# dex:explanation text:"Return the listed result."
class _ListContactsCompleted(dex.Step[QueryResult[ContactsPage]]):
    def get_step_type(self) -> str:
        return "FrontListContactsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ContactsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListContactsFlow(dex.Flow[ListContactsInput]):
    """List one bounded page of Front contacts."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListContactsCompleted()
        self._operation = new_list_contacts_step(
            step_type="FrontListContacts",
            step_input_type=ListContactsInput,
            annotations={
                "groupId": "front",
                "groupLabel": "Front",
                "explanation": "List one bounded page of Front contacts.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "FrontListContactsPython"

    def get_steps(self) -> dex.StepList[ListContactsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:front group-label:"Front"
# dex:explanation text:"Return the listed result."
class _ListInboxesCompleted(dex.Step[QueryResult[DirectoryPage]]):
    def get_step_type(self) -> str:
        return "FrontListInboxesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[DirectoryPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListInboxesFlow(dex.Flow[ListInboxesInput]):
    """List the Front inboxes visible to the connection."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListInboxesCompleted()
        self._operation = new_list_inboxes_step(
            step_type="FrontListInboxes",
            step_input_type=ListInboxesInput,
            annotations={
                "groupId": "front",
                "groupLabel": "Front",
                "explanation": "List the Front inboxes visible to the connection.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "FrontListInboxesPython"

    def get_steps(self) -> dex.StepList[ListInboxesInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:front group-label:"Front"
# dex:explanation text:"Return the listed result."
class _ListTagsCompleted(dex.Step[QueryResult[DirectoryPage]]):
    def get_step_type(self) -> str:
        return "FrontListTagsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[DirectoryPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListTagsFlow(dex.Flow[ListTagsInput]):
    """List one bounded page of Front tags."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListTagsCompleted()
        self._operation = new_list_tags_step(
            step_type="FrontListTags",
            step_input_type=ListTagsInput,
            annotations={
                "groupId": "front",
                "groupLabel": "Front",
                "explanation": "List one bounded page of Front tags.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "FrontListTagsPython"

    def get_steps(self) -> dex.StepList[ListTagsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:front group-label:"Front"
# dex:explanation text:"Return the listed result."
class _ListTeammatesCompleted(dex.Step[QueryResult[DirectoryPage]]):
    def get_step_type(self) -> str:
        return "FrontListTeammatesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[DirectoryPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListTeammatesFlow(dex.Flow[ListTeammatesInput]):
    """List the Front teammates visible to the connection."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListTeammatesCompleted()
        self._operation = new_list_teammates_step(
            step_type="FrontListTeammates",
            step_input_type=ListTeammatesInput,
            annotations={
                "groupId": "front",
                "groupLabel": "Front",
                "explanation": "List the Front teammates visible to the connection.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "FrontListTeammatesPython"

    def get_steps(self) -> dex.StepList[ListTeammatesInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:front group-label:"Front"
# dex:explanation text:"Return the found result."
class _GetMessageCompleted(dex.Step[QueryResult[Message]]):
    def get_step_type(self) -> str:
        return "FrontGetMessageCompleted"

    def execute(self, context: dex.Context, input: QueryResult[Message]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetMessageFlow(dex.Flow[GetMessageInput]):
    """Read one Front message by its message ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetMessageCompleted()
        self._operation = new_get_message_step(
            step_type="FrontGetMessage",
            step_input_type=GetMessageInput,
            annotations={
                "groupId": "front",
                "groupLabel": "Front",
                "explanation": "Read one Front message by its message ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "FrontGetMessagePython"

    def get_steps(self) -> dex.StepList[GetMessageInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:front group-label:"Front"
# dex:explanation text:"Return the listed result."
class _ListConversationMessagesCompleted(dex.Step[QueryResult[MessagesPage]]):
    def get_step_type(self) -> str:
        return "FrontListConversationMessagesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[MessagesPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListConversationMessagesFlow(dex.Flow[ListConversationMessagesInput]):
    """List one bounded page of messages in a Front conversation."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListConversationMessagesCompleted()
        self._operation = new_list_conversation_messages_step(
            step_type="FrontListConversationMessages",
            step_input_type=ListConversationMessagesInput,
            annotations={
                "groupId": "front",
                "groupLabel": "Front",
                "explanation": "List one bounded page of messages in a Front conversation.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "FrontListConversationMessagesPython"

    def get_steps(self) -> dex.StepList[ListConversationMessagesInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:front group-label:"Front"
# dex:explanation text:"Return the listed result."
class _ListConversationCommentsCompleted(dex.Step[QueryResult[CommentsPage]]):
    def get_step_type(self) -> str:
        return "FrontListConversationCommentsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[CommentsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListConversationCommentsFlow(dex.Flow[ListConversationCommentsInput]):
    """List internal comments in a Front conversation."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListConversationCommentsCompleted()
        self._operation = new_list_conversation_comments_step(
            step_type="FrontListConversationComments",
            step_input_type=ListConversationCommentsInput,
            annotations={
                "groupId": "front",
                "groupLabel": "Front",
                "explanation": "List internal comments in a Front conversation.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "FrontListConversationCommentsPython"

    def get_steps(self) -> dex.StepList[ListConversationCommentsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:front group-label:"Front"
# dex:explanation text:"Return the sent result."
class _SendNewMessageCompleted(dex.Step[MutationResult[SentMessage]]):
    def get_step_type(self) -> str:
        return "FrontSendNewMessageCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SentMessage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SendNewMessageFlow(dex.Flow[SendNewMessageInput]):
    """Send a message that starts a Front conversation."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SendNewMessageCompleted()
        self._operation = new_send_new_message_step(
            step_type="FrontSendNewMessage",
            step_input_type=SendNewMessageInput,
            annotations={
                "groupId": "front",
                "groupLabel": "Front",
                "explanation": "Send a message that starts a Front conversation.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            sent=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "FrontSendNewMessagePython"

    def get_steps(self) -> dex.StepList[SendNewMessageInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
