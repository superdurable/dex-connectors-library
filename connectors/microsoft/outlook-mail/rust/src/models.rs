// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// Filter one page from a single mail folder. Filters combine.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct SearchMessagesInput {
    /// Folder ID or well-known name. Blank selects Inbox.
    pub folder: String,
    /// Bare sender address. Blank matches any sender.
    pub from: String,
    /// Subject substring. Blank matches any subject.
    pub subject_contains: String,
    /// Inclusive RFC 3339 receipt time, truncated to seconds.
    pub received_after: Option<String>,
    /// Exclusive RFC 3339 receipt time, truncated to seconds.
    pub received_before: Option<String>,
    /// Whether to return only unread messages.
    pub is_unread: bool,
    /// Page size from one to 50. Zero selects ten.
    pub limit: i32,
    /// Continuation from a prior page. When present, the other filters and limit are ignored.
    pub page_cursor: String,
}

/// One page of summaries ordered by received time, newest first.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct SearchMessagesOutput {
    /// Folder ID or resolved well-known name.
    pub folder: String,
    /// Message summaries, without bodies.
    pub messages: Vec<MessageSummary>,
    /// Whether the provider supplied a continuation.
    pub has_more: bool,
    /// The opaque next page cursor, when present.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub next_page_cursor: String,
}

/// Select a message for reading without changing mailbox state.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetMessageInput {
    /// Immutable Graph message ID from an earlier search or read.
    pub message_id: String,
}

/// A mailbox address and its optional display name.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct EmailAddress {
    /// Display name, when present.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub name: String,
    /// SMTP address.
    pub address: String,
}

/// A message's header fields and current mailbox state.
#[derive(Clone, Debug, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct MessageSummary {
    /// The immutable Graph message ID.
    pub id: String,
    /// The identifier shared by a conversation's messages.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub conversation_id: String,
    /// The Message-ID header exactly as returned by Graph.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub internet_message_id: String,
    /// Parent mail folder ID.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub folder_id: String,
    /// Subject truncated to 255 Unicode code points.
    pub subject: String,
    /// Author shown to recipients.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub from: Option<EmailAddress>,
    /// Mailbox that sent the message.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub sender: Option<EmailAddress>,
    /// Up to 50 Reply-To addresses.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub reply_to: Vec<EmailAddress>,
    /// Up to 50 To addresses.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub to: Vec<EmailAddress>,
    /// Up to 50 Cc addresses.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub cc: Vec<EmailAddress>,
    /// UTC RFC 3339 receipt time, or the zero timestamp if Graph omits it.
    pub received_at: String,
    /// UTC RFC 3339 send time. Drafts omit it.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub sent_at: Option<String>,
    /// Whether the message has been read.
    pub is_read: bool,
    /// Whether the message is a draft.
    #[serde(skip_serializing_if = "is_false")]
    pub is_draft: bool,
    /// Follow-up flag, normally notFlagged, flagged, or complete.
    pub flag_status: String,
    /// Up to 25 category names.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub categories: Vec<String>,
    /// Provider importance, when available.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub importance: String,
    /// Whether Graph reports non-inline attachments.
    pub has_attachments: bool,
    /// Body preview truncated to 255 Unicode code points.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub preview: String,
}

impl Default for MessageSummary {
    fn default() -> Self {
        Self {
            id: String::new(),
            conversation_id: String::new(),
            internet_message_id: String::new(),
            folder_id: String::new(),
            subject: String::new(),
            from: None,
            sender: None,
            reply_to: Vec::new(),
            to: Vec::new(),
            cc: Vec::new(),
            received_at: "0001-01-01T00:00:00Z".into(),
            sent_at: None,
            is_read: false,
            is_draft: false,
            flag_status: String::new(),
            categories: Vec::new(),
            importance: String::new(),
            has_attachments: false,
            preview: String::new(),
        }
    }
}

/// A message with bounded plain text and attachment metadata.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct Message {
    /// Header fields, serialized at the top level.
    #[serde(flatten)]
    pub summary: MessageSummary,
    /// Up to 50 Bcc addresses when available.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub bcc: Vec<EmailAddress>,
    /// Plain text bounded to 64 KiB of UTF-8.
    pub text: String,
    /// Whether the body text exceeded the limit.
    #[serde(skip_serializing_if = "is_false")]
    pub is_text_truncated: bool,
    /// text for a plain-text body, or html when the connector converted it.
    pub text_source: String,
    /// Outlook link supplied by Microsoft Graph.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub web_link: String,
    /// Up to 50 attachments. Content bytes are omitted.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub attachments: Vec<Attachment>,
    /// Whether further attachment metadata was available.
    #[serde(skip_serializing_if = "is_false")]
    pub is_attachment_list_truncated: bool,
}

/// Metadata for one attachment.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct Attachment {
    /// Graph attachment ID.
    pub id: String,
    /// Name of the file or attached Outlook item.
    pub name: String,
    /// Media type when Graph provides it.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub content_type: String,
    /// Attachment size in bytes.
    pub size_bytes: i64,
    /// Whether the attachment appears inline.
    #[serde(skip_serializing_if = "is_false")]
    pub is_inline: bool,
    /// Attachment kind, one of file, item, or reference.
    pub kind: String,
}

fn is_false(value: &bool) -> bool {
    !value
}

/// One new plain-text Outlook Mail message.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct SendMessageInput {
    /// Primary recipient addresses. At least one bare address is required.
    pub to: Vec<String>,
    /// Bare addresses that receive a copy.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub cc: Vec<String>,
    /// Bare addresses that receive a blind copy.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub bcc: Vec<String>,
    /// Bare reply addresses. Empty uses the mailbox address.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub reply_to: Vec<String>,
    /// Single subject line of at most 255 Unicode code points.
    pub subject: String,
    /// Plain-text body of at most 512 KiB.
    pub text: String,
}

/// A plain-text reply to an existing message.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ReplyToMessageInput {
    /// Immutable Graph ID of the original message.
    pub message_id: String,
    /// Plain-text reply of at most 512 KiB, placed above the quoted original.
    pub text: String,
    /// Whether to include the original To and Cc recipients.
    #[serde(skip_serializing_if = "is_false")]
    pub is_reply_all: bool,
}

/// The sent message or the draft to inspect after an uncertain send.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct SentMessage {
    /// Immutable Graph message ID, when known.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub message_id: String,
    /// Message-ID header, when Graph returned it.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub internet_message_id: String,
    /// Conversation ID, when Graph returned it.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub conversation_id: String,
    /// The subject Exchange stored.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub subject: String,
    /// To, Cc, and Bcc addresses in that order.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub recipients: Vec<String>,
    /// The draft marker derived from the stable Dex Call ID.
    pub idempotency_marker: String,
    /// Whether this attempt found a copy sent on an earlier attempt.
    #[serde(skip_serializing_if = "is_false")]
    pub was_already_sent: bool,
}
