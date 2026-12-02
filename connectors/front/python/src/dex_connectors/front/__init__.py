# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Front conversation and contact operations for Dex Python Flows."""

from .client import Client, Config, Credentials
from .connection import Connection, new_connection, new_connection_with_operations, new_project_connection
from .models import (
    Comment,
    Contact,
    ContactHandle,
    Conversation,
    ConversationDetails,
    ConversationReply,
    FindContactByEmailInput,
    FindContactByEmailOutput,
    GetConversationInput,
    Message,
    ReplyToConversationInput,
    SearchConversationsInput,
    SearchConversationsOutput,
    UpdateConversationInput,
    UpdateConversationOutput,
)
from .models import CommentsPage as CommentsPage
from .models import ContactsPage as ContactsPage
from .models import DirectoryPage as DirectoryPage
from .models import DirectoryRecord as DirectoryRecord
from .models import GetContactInput as GetContactInput
from .models import GetMessageInput as GetMessageInput
from .models import ListContactsInput as ListContactsInput
from .models import ListConversationCommentsInput as ListConversationCommentsInput
from .models import ListConversationMessagesInput as ListConversationMessagesInput
from .models import ListInboxesInput as ListInboxesInput
from .models import ListTagsInput as ListTagsInput
from .models import ListTeammatesInput as ListTeammatesInput
from .models import MessagesPage as MessagesPage
from .models import SendNewMessageInput as SendNewMessageInput
from .models import SentMessage as SentMessage
from .operations import build_reply_html
from .resources import GetContactOperation as GetContactOperation
from .resources import GetMessageOperation as GetMessageOperation
from .resources import ListContactsOperation as ListContactsOperation
from .resources import ListConversationCommentsOperation as ListConversationCommentsOperation
from .resources import ListConversationMessagesOperation as ListConversationMessagesOperation
from .resources import ListInboxesOperation as ListInboxesOperation
from .resources import ListTagsOperation as ListTagsOperation
from .resources import ListTeammatesOperation as ListTeammatesOperation
from .resources import SendNewMessageOperation as SendNewMessageOperation
from .steps import (
    new_find_contact_by_email_step,
    new_get_conversation_step,
    new_reply_to_conversation_step,
    new_search_conversations_step,
    new_update_conversation_step,
)
from .steps import new_get_contact_step as new_get_contact_step
from .steps import new_get_message_step as new_get_message_step
from .steps import new_list_contacts_step as new_list_contacts_step
from .steps import new_list_conversation_comments_step as new_list_conversation_comments_step
from .steps import new_list_conversation_messages_step as new_list_conversation_messages_step
from .steps import new_list_inboxes_step as new_list_inboxes_step
from .steps import new_list_tags_step as new_list_tags_step
from .steps import new_list_teammates_step as new_list_teammates_step
from .steps import new_send_new_message_step as new_send_new_message_step

__all__ = [
    "CommentsPage",
    "ContactsPage",
    "DirectoryPage",
    "DirectoryRecord",
    "GetContactInput",
    "GetContactOperation",
    "GetMessageInput",
    "GetMessageOperation",
    "ListContactsInput",
    "ListContactsOperation",
    "ListConversationCommentsInput",
    "ListConversationCommentsOperation",
    "ListConversationMessagesInput",
    "ListConversationMessagesOperation",
    "ListInboxesInput",
    "ListInboxesOperation",
    "ListTagsInput",
    "ListTagsOperation",
    "ListTeammatesInput",
    "ListTeammatesOperation",
    "MessagesPage",
    "SendNewMessageInput",
    "SendNewMessageOperation",
    "SentMessage",
    "new_get_contact_step",
    "new_get_message_step",
    "new_list_contacts_step",
    "new_list_conversation_comments_step",
    "new_list_conversation_messages_step",
    "new_list_inboxes_step",
    "new_list_tags_step",
    "new_list_teammates_step",
    "new_send_new_message_step",
    "Client",
    "Config",
    "Credentials",
    "Connection",
    "new_connection",
    "new_connection_with_operations",
    "new_project_connection",
    "Comment",
    "Contact",
    "ContactHandle",
    "Conversation",
    "ConversationDetails",
    "ConversationReply",
    "FindContactByEmailInput",
    "FindContactByEmailOutput",
    "GetConversationInput",
    "Message",
    "ReplyToConversationInput",
    "SearchConversationsInput",
    "SearchConversationsOutput",
    "UpdateConversationInput",
    "UpdateConversationOutput",
    "build_reply_html",
    "new_find_contact_by_email_step",
    "new_get_conversation_step",
    "new_reply_to_conversation_step",
    "new_search_conversations_step",
    "new_update_conversation_step",
]
