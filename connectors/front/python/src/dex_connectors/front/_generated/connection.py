# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, FIND_CONTACT_BY_EMAIL_DEFINITION, GET_CONTACT_DEFINITION, GET_CONVERSATION_DEFINITION, GET_MESSAGE_DEFINITION, LIST_CONTACTS_DEFINITION, LIST_CONVERSATION_COMMENTS_DEFINITION, LIST_CONVERSATION_MESSAGES_DEFINITION, LIST_INBOXES_DEFINITION, LIST_TAGS_DEFINITION, LIST_TEAMMATES_DEFINITION, REPLY_TO_CONVERSATION_DEFINITION, SEARCH_CONVERSATIONS_DEFINITION, SEND_NEW_MESSAGE_DEFINITION, UPDATE_CONVERSATION_DEFINITION
from ..models import CommentsPage, Contact, ContactsPage, ConversationDetails, ConversationReply, DirectoryPage, FindContactByEmailInput, FindContactByEmailOutput, GetContactInput, GetConversationInput, GetMessageInput, ListContactsInput, ListConversationCommentsInput, ListConversationMessagesInput, ListInboxesInput, ListTagsInput, ListTeammatesInput, Message, MessagesPage, ReplyToConversationInput, SearchConversationsInput, SearchConversationsOutput, SendNewMessageInput, SentMessage, UpdateConversationInput, UpdateConversationOutput

class Connection:

    __slots__ = ('_search_conversations', '_get_conversation', '_reply_to_conversation', '_update_conversation', '_find_contact_by_email', '_get_contact', '_list_contacts', '_list_inboxes', '_list_tags', '_list_teammates', '_get_message', '_list_conversation_messages', '_list_conversation_comments', '_send_new_message', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        search_conversations: Query[SearchConversationsInput, SearchConversationsOutput],
        get_conversation: Query[GetConversationInput, ConversationDetails],
        reply_to_conversation: Mutation[ReplyToConversationInput, ConversationReply],
        update_conversation: Mutation[UpdateConversationInput, UpdateConversationOutput],
        find_contact_by_email: Query[FindContactByEmailInput, FindContactByEmailOutput],
        get_contact: Query[GetContactInput, Contact],
        list_contacts: Query[ListContactsInput, ContactsPage],
        list_inboxes: Query[ListInboxesInput, DirectoryPage],
        list_tags: Query[ListTagsInput, DirectoryPage],
        list_teammates: Query[ListTeammatesInput, DirectoryPage],
        get_message: Query[GetMessageInput, Message],
        list_conversation_messages: Query[ListConversationMessagesInput, MessagesPage],
        list_conversation_comments: Query[ListConversationCommentsInput, CommentsPage],
        send_new_message: Mutation[SendNewMessageInput, SentMessage],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or search_conversations is None or get_conversation is None or reply_to_conversation is None or update_conversation is None or find_contact_by_email is None or get_contact is None or list_contacts is None or list_inboxes is None or list_tags is None or list_teammates is None or get_message is None or list_conversation_messages is None or list_conversation_comments is None or send_new_message is None:
            raise ValueError("Front connection provider and operations are required")
        if search_conversations.definition().operation != SEARCH_CONVERSATIONS_DEFINITION.operation:
            raise ValueError("Front connection operation identity differs")
        if get_conversation.definition().operation != GET_CONVERSATION_DEFINITION.operation:
            raise ValueError("Front connection operation identity differs")
        if reply_to_conversation.definition().operation != REPLY_TO_CONVERSATION_DEFINITION.operation:
            raise ValueError("Front connection operation identity differs")
        if update_conversation.definition().operation != UPDATE_CONVERSATION_DEFINITION.operation:
            raise ValueError("Front connection operation identity differs")
        if find_contact_by_email.definition().operation != FIND_CONTACT_BY_EMAIL_DEFINITION.operation:
            raise ValueError("Front connection operation identity differs")
        if get_contact.definition().operation != GET_CONTACT_DEFINITION.operation:
            raise ValueError("Front connection operation identity differs")
        if list_contacts.definition().operation != LIST_CONTACTS_DEFINITION.operation:
            raise ValueError("Front connection operation identity differs")
        if list_inboxes.definition().operation != LIST_INBOXES_DEFINITION.operation:
            raise ValueError("Front connection operation identity differs")
        if list_tags.definition().operation != LIST_TAGS_DEFINITION.operation:
            raise ValueError("Front connection operation identity differs")
        if list_teammates.definition().operation != LIST_TEAMMATES_DEFINITION.operation:
            raise ValueError("Front connection operation identity differs")
        if get_message.definition().operation != GET_MESSAGE_DEFINITION.operation:
            raise ValueError("Front connection operation identity differs")
        if list_conversation_messages.definition().operation != LIST_CONVERSATION_MESSAGES_DEFINITION.operation:
            raise ValueError("Front connection operation identity differs")
        if list_conversation_comments.definition().operation != LIST_CONVERSATION_COMMENTS_DEFINITION.operation:
            raise ValueError("Front connection operation identity differs")
        if send_new_message.definition().operation != SEND_NEW_MESSAGE_DEFINITION.operation:
            raise ValueError("Front connection operation identity differs")
        self.reference = reference
        self._search_conversations = search_conversations
        self._get_conversation = get_conversation
        self._reply_to_conversation = reply_to_conversation
        self._update_conversation = update_conversation
        self._find_contact_by_email = find_contact_by_email
        self._get_contact = get_contact
        self._list_contacts = list_contacts
        self._list_inboxes = list_inboxes
        self._list_tags = list_tags
        self._list_teammates = list_teammates
        self._get_message = get_message
        self._list_conversation_messages = list_conversation_messages
        self._list_conversation_comments = list_conversation_comments
        self._send_new_message = send_new_message
        self._client = client

    def search_conversations(self) -> Query[SearchConversationsInput, SearchConversationsOutput]:
        return self._search_conversations

    def get_conversation(self) -> Query[GetConversationInput, ConversationDetails]:
        return self._get_conversation

    def reply_to_conversation(self) -> Mutation[ReplyToConversationInput, ConversationReply]:
        return self._reply_to_conversation

    def update_conversation(self) -> Mutation[UpdateConversationInput, UpdateConversationOutput]:
        return self._update_conversation

    def find_contact_by_email(self) -> Query[FindContactByEmailInput, FindContactByEmailOutput]:
        return self._find_contact_by_email

    def get_contact(self) -> Query[GetContactInput, Contact]:
        return self._get_contact

    def list_contacts(self) -> Query[ListContactsInput, ContactsPage]:
        return self._list_contacts

    def list_inboxes(self) -> Query[ListInboxesInput, DirectoryPage]:
        return self._list_inboxes

    def list_tags(self) -> Query[ListTagsInput, DirectoryPage]:
        return self._list_tags

    def list_teammates(self) -> Query[ListTeammatesInput, DirectoryPage]:
        return self._list_teammates

    def get_message(self) -> Query[GetMessageInput, Message]:
        return self._get_message

    def list_conversation_messages(self) -> Query[ListConversationMessagesInput, MessagesPage]:
        return self._list_conversation_messages

    def list_conversation_comments(self) -> Query[ListConversationCommentsInput, CommentsPage]:
        return self._list_conversation_comments

    def send_new_message(self) -> Mutation[SendNewMessageInput, SentMessage]:
        return self._send_new_message

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "front.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Front connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.front.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Front client is required")
    return Connection(reference, client.search_conversations(), client.get_conversation(), client.reply_to_conversation(), client.update_conversation(), client.find_contact_by_email(), client.get_contact(), client.list_contacts(), client.list_inboxes(), client.list_tags(), client.list_teammates(), client.get_message(), client.list_conversation_messages(), client.list_conversation_comments(), client.send_new_message(), client)

setattr(new_connection, '__module__', 'dex_connectors.front.connection')


def new_connection_with_operations(
    search_conversations: Query[SearchConversationsInput, SearchConversationsOutput],
    get_conversation: Query[GetConversationInput, ConversationDetails],
    reply_to_conversation: Mutation[ReplyToConversationInput, ConversationReply],
    update_conversation: Mutation[UpdateConversationInput, UpdateConversationOutput],
    find_contact_by_email: Query[FindContactByEmailInput, FindContactByEmailOutput],
    get_contact: Query[GetContactInput, Contact],
    list_contacts: Query[ListContactsInput, ContactsPage],
    list_inboxes: Query[ListInboxesInput, DirectoryPage],
    list_tags: Query[ListTagsInput, DirectoryPage],
    list_teammates: Query[ListTeammatesInput, DirectoryPage],
    get_message: Query[GetMessageInput, Message],
    list_conversation_messages: Query[ListConversationMessagesInput, MessagesPage],
    list_conversation_comments: Query[ListConversationCommentsInput, CommentsPage],
    send_new_message: Mutation[SendNewMessageInput, SentMessage],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, search_conversations, get_conversation, reply_to_conversation, update_conversation, find_contact_by_email, get_contact, list_contacts, list_inboxes, list_tags, list_teammates, get_message, list_conversation_messages, list_conversation_comments, send_new_message)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.front.connection')


class CredentialMaterialError(ValueError):
    "Stored Front credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("Front stored credential does not match the connector credential fields")
        if set(material) - set(('api_token',)):
            raise CredentialMaterialError("Front stored credential does not match the connector credential fields")
        api_token = material.get("api_token")
        if api_token is not None and not (isinstance(api_token, str)):
            raise CredentialMaterialError("Front credential api_token has an invalid type")
        if not api_token:
            raise CredentialMaterialError("Front credential api_token is required")
        return Credentials(SecretString(api_token))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Front connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Front project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Front project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.front.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"maxResponseBytes"}:
        raise ValueError("Front configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Front configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
