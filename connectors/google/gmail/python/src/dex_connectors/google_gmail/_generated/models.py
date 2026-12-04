# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from dataclasses import dataclass, field as _dataclass_field
from datetime import UTC, datetime
from typing import Any

from .timestamps import parse_go_datetime, validate_go_datetime

def _replace_nil_slices(value: Any, depth: int) -> Any:
    if value is None:
        return ()
    if depth == 1:
        return tuple(value)
    return tuple(_replace_nil_slices(item, depth - 1) for item in value)


# GetLabelInput identifies one Gmail label.
@dataclass(frozen=True, slots=True)
class GetLabelInput:
    # LabelID is the immutable Gmail label ID.
    label_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'labelId'})


setattr(GetLabelInput, '__module__', 'dex_connectors.google_gmail.models')


# Label is a Gmail label with its message and thread counts.
@dataclass(frozen=True, slots=True)
class Label:
    # ID is the immutable Gmail label ID.
    id: str = ''
    # Name is the display name in Gmail.
    name: str = ''
    # Type is system or user.
    type: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # MessagesTotal counts messages carrying the label.
    messages_total: int = _dataclass_field(default=0, metadata={'dex_json_name': 'messagesTotal', 'dex_json_omit_default': True})
    # MessagesUnread counts unread messages carrying the label.
    messages_unread: int = _dataclass_field(default=0, metadata={'dex_json_name': 'messagesUnread', 'dex_json_omit_default': True})
    # ThreadsTotal counts threads carrying the label.
    threads_total: int = _dataclass_field(default=0, metadata={'dex_json_name': 'threadsTotal', 'dex_json_omit_default': True})
    # ThreadsUnread counts unread threads carrying the label.
    threads_unread: int = _dataclass_field(default=0, metadata={'dex_json_name': 'threadsUnread', 'dex_json_omit_default': True})


setattr(Label, '__module__', 'dex_connectors.google_gmail.models')


# GetMessageInput identifies one Gmail message.
@dataclass(frozen=True, slots=True)
class GetMessageInput:
    # MessageID is the provider message identifier.
    message_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'messageId'})


setattr(GetMessageInput, '__module__', 'dex_connectors.google_gmail.models')


# Message is one decoded Gmail message.
@dataclass(frozen=True, slots=True)
class Message:
    # MessageID is the provider message identifier.
    message_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'messageId'})
    # ThreadID is the provider conversation thread identifier.
    thread_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'threadId'})
    # RFCMessageID is the decoded Message-ID header.
    rfc_message_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'rfcMessageId', 'dex_json_omit_default': True})
    # InReplyTo is the decoded In-Reply-To header.
    in_reply_to: str = _dataclass_field(default='', metadata={'dex_json_name': 'inReplyTo', 'dex_json_omit_default': True})
    # References is the decoded References header.
    references: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # From is the sender address.
    from_: str = _dataclass_field(default='', metadata={'dex_json_name': 'from'})
    # ReplyTo is the decoded Reply-To header.
    reply_to: str = _dataclass_field(default='', metadata={'dex_json_name': 'replyTo', 'dex_json_omit_default': True})
    # To lists recipient addresses.
    to: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})
    # Subject is the message subject.
    subject: str = ''
    # TextBody is the plain-text message body.
    text_body: str = _dataclass_field(default='', metadata={'dex_json_name': 'textBody', 'dex_json_omit_default': True})
    # HTMLBody is the optional HTML message body.
    html_body: str = _dataclass_field(default='', metadata={'dex_json_name': 'htmlBody', 'dex_json_omit_default': True})
    # Snippet is the snippet for message.
    snippet: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # ReceivedAt is the received at for message.
    received_at: datetime = _dataclass_field(default_factory=lambda: datetime.min.replace(tzinfo=UTC), metadata={'dex_json_name': 'receivedAt', 'dex_json_format': 'rfc3339'})
    # LabelIDs lists the Gmail labels applied to the message.
    label_ids: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'labelIds', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        if isinstance(self.received_at, str):
            object.__setattr__(self, 'received_at', parse_go_datetime(self.received_at, 'received_at'))
        elif self.received_at is not None:
            validate_go_datetime(self.received_at, 'received_at')


setattr(Message, '__module__', 'dex_connectors.google_gmail.models')


# GetThreadInput identifies one Gmail conversation.
@dataclass(frozen=True, slots=True)
class GetThreadInput:
    # ThreadID is the Gmail thread ID.
    thread_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'threadId'})


setattr(GetThreadInput, '__module__', 'dex_connectors.google_gmail.models')


# Thread contains the decoded messages in one Gmail conversation.
@dataclass(frozen=True, slots=True)
class Thread:
    # ID is the Gmail thread ID.
    id: str = ''
    # Snippet is Gmail's short preview.
    snippet: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Messages are decoded in Gmail's order.
    messages: tuple[Message, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'messages', _replace_nil_slices(self.messages, 1))


Thread.__annotations__['messages'] = tuple[Message, ...] | None
Thread.__dataclass_fields__['messages'].type = tuple[Message, ...] | None
setattr(Thread, '__module__', 'dex_connectors.google_gmail.models')


# ListLabelsInput requests all labels visible to the connected account.
@dataclass(frozen=True, slots=True)
class ListLabelsInput:
    pass


setattr(ListLabelsInput, '__module__', 'dex_connectors.google_gmail.models')


# LabelsList contains all labels returned by Gmail.
@dataclass(frozen=True, slots=True)
class LabelsList:
    # Labels contains system and user labels.
    labels: tuple[Label, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'labels', _replace_nil_slices(self.labels, 1))


LabelsList.__annotations__['labels'] = tuple[Label, ...] | None
LabelsList.__dataclass_fields__['labels'].type = tuple[Label, ...] | None
setattr(LabelsList, '__module__', 'dex_connectors.google_gmail.models')


# ListMessagesInput selects one page of Gmail message identities.
@dataclass(frozen=True, slots=True)
class ListMessagesInput:
    # Query uses Gmail search syntax, such as from:ada@example.com is:unread.
    query: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # LabelIDs requires every named label on a returned message.
    label_ids: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'labelIds', 'dex_json_omit_default': True})
    # MaxResults is 1 through 500; zero uses Gmail's default of 100.
    max_results: int = _dataclass_field(default=0, metadata={'dex_json_name': 'maxResults', 'dex_json_omit_default': True})
    # PageToken is the cursor returned by the preceding page.
    page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'pageToken', 'dex_json_omit_default': True})
    # IncludeSpamTrash also searches Spam and Trash when true.
    include_spam_trash: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'includeSpamTrash', 'dex_json_omit_default': True})


setattr(ListMessagesInput, '__module__', 'dex_connectors.google_gmail.models')


# MessageIdentity contains the IDs returned by Gmail's message list.
@dataclass(frozen=True, slots=True)
class MessageIdentity:
    # ID is the Gmail message ID.
    id: str = ''
    # ThreadID identifies the containing conversation.
    thread_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'threadId'})


setattr(MessageIdentity, '__module__', 'dex_connectors.google_gmail.models')


# MessagesPage contains one message list page.
@dataclass(frozen=True, slots=True)
class MessagesPage:
    # Messages contains IDs; call getMessage to read bodies.
    messages: tuple[MessageIdentity, ...] = ()
    # NextPageToken is blank on the last page.
    next_page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextPageToken', 'dex_json_omit_default': True})
    # ResultSizeEstimate is Gmail's approximate total match count.
    result_size_estimate: int = _dataclass_field(default=0, metadata={'dex_json_name': 'resultSizeEstimate'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'messages', _replace_nil_slices(self.messages, 1))


MessagesPage.__annotations__['messages'] = tuple[MessageIdentity, ...] | None
MessagesPage.__dataclass_fields__['messages'].type = tuple[MessageIdentity, ...] | None
setattr(MessagesPage, '__module__', 'dex_connectors.google_gmail.models')


# ListThreadsInput selects one page of Gmail thread identities.
@dataclass(frozen=True, slots=True)
class ListThreadsInput:
    # Query uses Gmail search syntax.
    query: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # LabelIDs requires each named label on a matching thread.
    label_ids: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'labelIds', 'dex_json_omit_default': True})
    # MaxResults is 1 through 500; zero uses Gmail's default.
    max_results: int = _dataclass_field(default=0, metadata={'dex_json_name': 'maxResults', 'dex_json_omit_default': True})
    # PageToken is the cursor returned by a previous page.
    page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'pageToken', 'dex_json_omit_default': True})
    # IncludeSpamTrash also searches Spam and Trash when true.
    include_spam_trash: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'includeSpamTrash', 'dex_json_omit_default': True})


setattr(ListThreadsInput, '__module__', 'dex_connectors.google_gmail.models')


# ThreadIdentity contains the identity and snippet returned by a thread list.
@dataclass(frozen=True, slots=True)
class ThreadIdentity:
    # ID is the Gmail thread ID.
    id: str = ''
    # Snippet is Gmail's short preview.
    snippet: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ThreadIdentity, '__module__', 'dex_connectors.google_gmail.models')


# ThreadsPage contains one thread list page.
@dataclass(frozen=True, slots=True)
class ThreadsPage:
    # Threads contains IDs; call getThread to read messages.
    threads: tuple[ThreadIdentity, ...] = ()
    # NextPageToken is blank on the last page.
    next_page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextPageToken', 'dex_json_omit_default': True})
    # ResultSizeEstimate is Gmail's approximate total match count.
    result_size_estimate: int = _dataclass_field(default=0, metadata={'dex_json_name': 'resultSizeEstimate'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'threads', _replace_nil_slices(self.threads, 1))


ThreadsPage.__annotations__['threads'] = tuple[ThreadIdentity, ...] | None
ThreadsPage.__dataclass_fields__['threads'].type = tuple[ThreadIdentity, ...] | None
setattr(ThreadsPage, '__module__', 'dex_connectors.google_gmail.models')


# ReplyToMessageInput identifies a message and supplies the reply body.
@dataclass(frozen=True, slots=True)
class ReplyToMessageInput:
    # MessageID is the provider message identifier.
    message_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'messageId'})
    # TextBody is the plain-text message body.
    text_body: str = _dataclass_field(default='', metadata={'dex_json_name': 'textBody'})
    # HTMLBody is the optional HTML message body.
    html_body: str = _dataclass_field(default='', metadata={'dex_json_name': 'htmlBody', 'dex_json_omit_default': True})


setattr(ReplyToMessageInput, '__module__', 'dex_connectors.google_gmail.models')


# SendMessageOutput contains the provider response fields for send message.
@dataclass(frozen=True, slots=True)
class SendMessageOutput:
    # Sender is the authenticated sender address.
    sender: str = ''
    # Recipients lists resolved addresses; it is empty when an earlier reply is found before reading its source.
    recipients: tuple[str, ...] = ()
    # MessageID is the provider message identifier; empty when Gmail accepted a send but read-back found no ID.
    message_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'messageId'})
    # ThreadID is the provider conversation thread identifier. When an accepted reply lacks IDs, it is the requested thread.
    # When an accepted new message lacks IDs, it is empty.
    thread_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'threadId'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'recipients', _replace_nil_slices(self.recipients, 1))


SendMessageOutput.__annotations__['recipients'] = tuple[str, ...] | None
SendMessageOutput.__dataclass_fields__['recipients'].type = tuple[str, ...] | None
setattr(SendMessageOutput, '__module__', 'dex_connectors.google_gmail.models')


# SendMessageInput contains the provider request fields for send message.
@dataclass(frozen=True, slots=True)
class SendMessageInput:
    # To lists recipient addresses.
    to: tuple[str, ...] = ()
    # Subject is the message subject.
    subject: str = ''
    # TextBody is the plain-text message body.
    text_body: str = _dataclass_field(default='', metadata={'dex_json_name': 'textBody'})
    # HTMLBody is the optional HTML message body.
    html_body: str = _dataclass_field(default='', metadata={'dex_json_name': 'htmlBody', 'dex_json_omit_default': True})
    # ListUnsubscribe optionally lists one or two unsubscribe targets for the RFC 2369 List-Unsubscribe header,
    # each an absolute https: URL or a mailto: URI of at most 512 characters, without spaces, angle brackets,
    # commas or line breaks.
    list_unsubscribe: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'listUnsubscribe', 'dex_json_omit_default': True})
    # ListUnsubscribeOneClick adds the RFC 8058 header List-Unsubscribe-Post: List-Unsubscribe=One-Click, so mail
    # clients can unsubscribe with one POST; it requires an https: target in ListUnsubscribe.
    list_unsubscribe_one_click: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'listUnsubscribeOneClick', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'to', _replace_nil_slices(self.to, 1))


SendMessageInput.__annotations__['to'] = tuple[str, ...] | None
SendMessageInput.__dataclass_fields__['to'].type = tuple[str, ...] | None
setattr(SendMessageInput, '__module__', 'dex_connectors.google_gmail.models')


# MessageEvent is the stable, metadata-only payload emitted by Gmail Triggers.
@dataclass(frozen=True, slots=True)
class MessageEvent:
    # PrimaryEmail is the primary email returned by Gmail.
    primary_email: str = _dataclass_field(default='', metadata={'dex_json_name': 'primaryEmail'})
    # MessageID is the provider message identifier.
    message_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'messageId'})
    # ThreadID is the provider conversation thread identifier.
    thread_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'threadId'})
    # From is the sender address.
    from_: str = _dataclass_field(default='', metadata={'dex_json_name': 'from'})
    # Subject is the message subject.
    subject: str = ''
    # Snippet is the snippet returned by Gmail.
    snippet: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # ReceivedAt is the received at returned by Gmail.
    received_at: datetime = _dataclass_field(default_factory=lambda: datetime.min.replace(tzinfo=UTC), metadata={'dex_json_name': 'receivedAt', 'dex_json_format': 'rfc3339'})
    # IsReply is the is reply returned by Gmail.
    is_reply: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'isReply'})

    def __post_init__(self) -> None:
        if isinstance(self.received_at, str):
            object.__setattr__(self, 'received_at', parse_go_datetime(self.received_at, 'received_at'))
        elif self.received_at is not None:
            validate_go_datetime(self.received_at, 'received_at')


setattr(MessageEvent, '__module__', 'dex_connectors.google_gmail.models')


# MessageMatcher filters received Gmail messages by sender and text.
@dataclass(frozen=True, slots=True)
class MessageMatcher:
    # MessageContains requires this case-insensitive substring when non-empty.
    message_contains: str = _dataclass_field(default='', metadata={'dex_json_name': 'messageContains', 'dex_json_omit_default': True})
    # SenderEmails limits matches to these canonical sender addresses when non-empty.
    sender_emails: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'senderEmails', 'dex_json_omit_default': True})


setattr(MessageMatcher, '__module__', 'dex_connectors.google_gmail.models')


# MessageReceivedTriggerConfiguration configures root-message polling.
@dataclass(frozen=True, slots=True)
class MessageReceivedTriggerConfiguration:
    # SearchQuery specifies search query for message received trigger configuration.
    search_query: str = _dataclass_field(default='', metadata={'dex_json_name': 'searchQuery', 'dex_json_omit_default': True})
    # MessageMatcher specifies message matcher for message received trigger configuration.
    message_matcher: MessageMatcher | None = _dataclass_field(default=None, metadata={'dex_json_name': 'messageMatcher', 'dex_json_omit_default': True})


setattr(MessageReceivedTriggerConfiguration, '__module__', 'dex_connectors.google_gmail.models')


# ReplyReceivedTriggerConfiguration configures reply polling.
@dataclass(frozen=True, slots=True)
class ReplyReceivedTriggerConfiguration:
    # SearchQuery specifies search query for reply received trigger configuration.
    search_query: str = _dataclass_field(default='', metadata={'dex_json_name': 'searchQuery', 'dex_json_omit_default': True})
    # ReplyMatcher specifies reply matcher for reply received trigger configuration.
    reply_matcher: MessageMatcher | None = _dataclass_field(default=None, metadata={'dex_json_name': 'replyMatcher', 'dex_json_omit_default': True})


setattr(ReplyReceivedTriggerConfiguration, '__module__', 'dex_connectors.google_gmail.models')
