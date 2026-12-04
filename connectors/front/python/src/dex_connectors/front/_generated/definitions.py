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

CONNECTOR_ID = "front"
PROVIDER = "front"
SEARCH_CONVERSATIONS_OPERATION_ID = "searchConversations"
GET_CONVERSATION_OPERATION_ID = "getConversation"
REPLY_TO_CONVERSATION_OPERATION_ID = "replyToConversation"
UPDATE_CONVERSATION_OPERATION_ID = "updateConversation"
FIND_CONTACT_BY_EMAIL_OPERATION_ID = "findContactByEmail"
GET_CONTACT_OPERATION_ID = "getContact"
LIST_CONTACTS_OPERATION_ID = "listContacts"
LIST_INBOXES_OPERATION_ID = "listInboxes"
LIST_TAGS_OPERATION_ID = "listTags"
LIST_TEAMMATES_OPERATION_ID = "listTeammates"
GET_MESSAGE_OPERATION_ID = "getMessage"
LIST_CONVERSATION_MESSAGES_OPERATION_ID = "listConversationMessages"
LIST_CONVERSATION_COMMENTS_OPERATION_ID = "listConversationComments"
SEND_NEW_MESSAGE_OPERATION_ID = "sendNewMessage"
DEFECT = "defect"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
MERGED = "merged"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
REPLIED = "replied"
SEARCHED = "searched"
SENT = "sent"
UNCERTAIN = "uncertain"
UPDATED = "updated"

SEARCH_CONVERSATIONS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, SEARCH_CONVERSATIONS_OPERATION_ID),
    (
        BranchDefinition(SEARCHED, "Front returned one page of matching conversations; it may be empty.", False),
        BranchDefinition(PROVIDER_REJECTED, "Front conclusively rejected the search, such as an invalid token, a token without conversation read access, or an expired page token.", True),
        BranchDefinition(INVALID_RESPONSE, "Front returned a malformed or oversized page, or a next-page link outside Front's API hosts.", True),
        BranchDefinition(DEFECT, "Local input, connection configuration, or connector definition is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_CONVERSATION_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_CONVERSATION_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Front returned the conversation with its newest messages and comments.", False),
        BranchDefinition(MERGED, "The conversation was merged into another; mergedIntoConversationId names the conversation to read instead.", True),
        BranchDefinition(NOT_FOUND, "The conversation does not exist or is not visible to the API token.", True),
        BranchDefinition(PROVIDER_REJECTED, "Front conclusively rejected the read, such as an invalid token or a token without message or comment read access.", True),
        BranchDefinition(INVALID_RESPONSE, "Front returned a malformed or oversized conversation, message page, or comment list.", True),
        BranchDefinition(DEFECT, "Local input, connection configuration, or connector definition is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

REPLY_TO_CONVERSATION_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, REPLY_TO_CONVERSATION_OPERATION_ID),
    (
        BranchDefinition(REPLIED, "Front accepted the reply for delivery or created the comment.", False),
        BranchDefinition(NOT_FOUND, "The conversation does not exist or is not visible to the API token (HTTP 404); nothing was sent. A merged conversation's 301 is an unknown outcome instead.", True),
        BranchDefinition(PROVIDER_REJECTED, "Front conclusively rejected the reply or comment, such as a token without send permission or an unknown author; nothing was sent.", True),
        BranchDefinition(UNCERTAIN, "The reply or comment may exist: the send cap is reached after answers that were lost, late, 409, a 3xx such as a merged conversation's 301, an unlisted status, an ambiguous server error, or a refusal with an unreadable body; Front accepted it with a 2xx that carries no usable provider ID; a refusal or a reconnection requirement follows a possible earlier send; or an accepted write could not be read back, such as after a terminal credential failure or a deleted comment. Without a provider ID, an unknown outcome is resent while the cap allows; a 2xx is never resent.", True),
        BranchDefinition(DEFECT, "Local input, connection credentials that require reauthorization or are unusable before a first send, or the connector definition is invalid; transient credential failures Retry.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=RetryPolicy(timedelta(seconds=1), 2, timedelta(seconds=60), 5, timedelta(seconds=300)),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_CONVERSATION_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_CONVERSATION_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "The conversation holds the requested status, assignee, and tags, written now or by an earlier attempt.", False),
        BranchDefinition(NOT_FOUND, "The conversation does not exist, was merged, or is not visible to the API token.", True),
        BranchDefinition(PROVIDER_REJECTED, "Front conclusively rejected a change, such as an unknown teammate, tag, or ticket status; changes sent before it stay applied.", True),
        BranchDefinition(INVALID_RESPONSE, "Declared for compatibility and no longer selected: an earlier attempt's change may have applied, so a malformed or oversized conversation on any read is retried.", True),
        BranchDefinition(DEFECT, "Local input, connection configuration, or connector definition is invalid, or the connection needs reconnection on the first attempt; a transient credential failure, or one after an earlier attempt, Retries.", True),
    ),
    StepDefaults(
        timedelta(seconds=60),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

FIND_CONTACT_BY_EMAIL_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, FIND_CONTACT_BY_EMAIL_OPERATION_ID),
    (
        BranchDefinition(FOUND, "A Front contact has the email handle.", False),
        BranchDefinition(NOT_FOUND, "No Front contact has the email handle.", True),
        BranchDefinition(PROVIDER_REJECTED, "Front conclusively rejected the lookup, such as an invalid token or a token without contact read access.", True),
        BranchDefinition(INVALID_RESPONSE, "Front returned a malformed or oversized contact.", True),
        BranchDefinition(DEFECT, "Local input, connection configuration, or connector definition is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_CONTACT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_CONTACT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Front returned the requested contact.", False),
        BranchDefinition(NOT_FOUND, "Front could not find the contact.", True),
        BranchDefinition(PROVIDER_REJECTED, "Front denied contact read access.", True),
        BranchDefinition(INVALID_RESPONSE, "Front returned an invalid contact.", True),
        BranchDefinition(DEFECT, "Contact ID or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_CONTACTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CONTACTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Front returned one contact page, possibly empty.", False),
        BranchDefinition(PROVIDER_REJECTED, "Front denied contact listing.", True),
        BranchDefinition(INVALID_RESPONSE, "Front returned an invalid contact page.", True),
        BranchDefinition(DEFECT, "Page input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_INBOXES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_INBOXES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Front returned the accessible resource list.", False),
        BranchDefinition(PROVIDER_REJECTED, "Front denied the resource read.", True),
        BranchDefinition(INVALID_RESPONSE, "Front returned an invalid resource list.", True),
        BranchDefinition(DEFECT, "Input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_TAGS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_TAGS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Front returned the accessible resource list.", False),
        BranchDefinition(PROVIDER_REJECTED, "Front denied the resource read.", True),
        BranchDefinition(INVALID_RESPONSE, "Front returned an invalid resource list.", True),
        BranchDefinition(DEFECT, "Input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_TEAMMATES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_TEAMMATES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Front returned the accessible resource list.", False),
        BranchDefinition(PROVIDER_REJECTED, "Front denied the resource read.", True),
        BranchDefinition(INVALID_RESPONSE, "Front returned an invalid resource list.", True),
        BranchDefinition(DEFECT, "Input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_MESSAGE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_MESSAGE_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Front returned the requested message.", False),
        BranchDefinition(NOT_FOUND, "Front could not find the message.", True),
        BranchDefinition(PROVIDER_REJECTED, "Front denied message read access.", True),
        BranchDefinition(INVALID_RESPONSE, "Front returned an invalid message.", True),
        BranchDefinition(DEFECT, "Message ID or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_CONVERSATION_MESSAGES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CONVERSATION_MESSAGES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Front returned one message page, possibly empty.", False),
        BranchDefinition(NOT_FOUND, "Front could not find the conversation.", True),
        BranchDefinition(PROVIDER_REJECTED, "Front denied message listing.", True),
        BranchDefinition(INVALID_RESPONSE, "Front returned an invalid message page.", True),
        BranchDefinition(DEFECT, "Conversation ID, page input, or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_CONVERSATION_COMMENTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CONVERSATION_COMMENTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Front returned the internal comments, possibly empty.", False),
        BranchDefinition(NOT_FOUND, "Front could not find the conversation.", True),
        BranchDefinition(PROVIDER_REJECTED, "Front denied comment listing.", True),
        BranchDefinition(INVALID_RESPONSE, "Front returned an invalid comment list.", True),
        BranchDefinition(DEFECT, "Conversation ID or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

SEND_NEW_MESSAGE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, SEND_NEW_MESSAGE_OPERATION_ID),
    (
        BranchDefinition(SENT, "Front accepted the message and returned its message UID.", False),
        BranchDefinition(PROVIDER_REJECTED, "Front conclusively rejected the first send.", True),
        BranchDefinition(UNCERTAIN, "The message may exist, but read-back cannot confirm it after the send cap or a lost provider ID.", True),
        BranchDefinition(DEFECT, "The channel address, recipient, text, or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)
