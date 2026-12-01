// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Attachment, EmailAddress, Message, MessageSummary, SearchMessagesOutput, SentMessage, requests,
};
use html5ever::tokenizer::{
    BufferQueue, Token, TokenSink, TokenSinkResult, Tokenizer, states::RawKind,
};
use serde::Deserialize;
use serde_json::Value;
use std::cell::{Cell, RefCell};

#[derive(Deserialize)]
#[serde(rename_all = "camelCase")]
struct Envelope {
    value: Vec<Value>,
    #[serde(rename = "@odata.nextLink")]
    next_link: Option<String>,
}

#[derive(Deserialize)]
#[serde(rename_all = "camelCase")]
struct GraphMessage {
    id: String,
    conversation_id: Option<String>,
    internet_message_id: Option<String>,
    parent_folder_id: Option<String>,
    subject: Option<String>,
    from: Option<GraphRecipient>,
    sender: Option<GraphRecipient>,
    reply_to: Option<Vec<GraphRecipient>>,
    to_recipients: Option<Vec<GraphRecipient>>,
    cc_recipients: Option<Vec<GraphRecipient>>,
    bcc_recipients: Option<Vec<GraphRecipient>>,
    received_date_time: Option<GraphTime>,
    sent_date_time: Option<GraphTime>,
    created_date_time: Option<GraphTime>,
    is_read: Option<bool>,
    is_draft: Option<bool>,
    flag: Option<GraphFlag>,
    categories: Option<Vec<Option<String>>>,
    importance: Option<String>,
    has_attachments: Option<bool>,
    body_preview: Option<String>,
    web_link: Option<String>,
    body: Option<GraphBody>,
}

#[derive(Deserialize)]
struct GraphRecipient {
    #[serde(rename = "emailAddress")]
    email_address: Option<GraphAddress>,
}

#[derive(Deserialize)]
struct GraphAddress {
    address: Option<String>,
    name: Option<String>,
}

#[derive(Deserialize)]
struct GraphFlag {
    #[serde(rename = "flagStatus")]
    flag_status: Option<String>,
}

#[derive(Deserialize)]
#[serde(rename_all = "camelCase")]
struct GraphBody {
    content_type: Option<String>,
    content: Option<String>,
}

#[derive(Deserialize)]
#[serde(try_from = "String")]
struct GraphTime(String);

impl TryFrom<String> for GraphTime {
    type Error = &'static str;

    fn try_from(value: String) -> Result<Self, Self::Error> {
        let time = requests::parse_time(&value)
            .ok_or("Invalid Microsoft Graph timestamp")?
            .to_utc();
        let mut output = time.format("%Y-%m-%dT%H:%M:%S%.f").to_string();
        if output.contains('.') {
            output.truncate(output.trim_end_matches('0').len());
        }
        output.push('Z');
        Ok(Self(output))
    }
}

#[derive(Deserialize)]
#[serde(rename_all = "camelCase")]
struct GraphAttachment {
    id: String,
    name: Option<String>,
    content_type: Option<String>,
    size: Option<i64>,
    is_inline: Option<bool>,
    #[serde(rename = "@odata.type")]
    odata_type: Option<String>,
}

pub(crate) fn search(folder: String, body: &[u8]) -> Option<SearchMessagesOutput> {
    let envelope: Envelope = serde_json::from_slice(body).ok()?;
    let cursor = envelope.next_link.unwrap_or_default();
    if !cursor.is_empty() {
        requests::cursor_path(&cursor)?;
    }
    let messages = envelope
        .value
        .into_iter()
        .take(50)
        .map(|value| {
            let wire: GraphMessage = serde_json::from_value(value).ok()?;
            summary(&wire)
        })
        .collect::<Option<Vec<_>>>()?;
    Some(SearchMessagesOutput {
        folder,
        messages,
        has_more: !cursor.is_empty(),
        next_page_cursor: cursor,
    })
}

pub(crate) fn full_message(body: &[u8]) -> Option<Message> {
    let wire: GraphMessage = serde_json::from_slice(body).ok()?;
    let summary = summary(&wire)?;
    let mut text = String::new();
    let mut text_source = "text";
    if let Some(body) = wire.body {
        text = body.content.unwrap_or_default();
        if body
            .content_type
            .as_deref()
            .is_some_and(|kind| kind.eq_ignore_ascii_case("html"))
        {
            text = extract_html_text(&text);
            text_source = "html";
        }
    }
    let is_text_truncated = text.len() > 64 * 1024;
    if is_text_truncated {
        text.truncate(text.floor_char_boundary(64 * 1024));
    }
    Some(Message {
        summary,
        bcc: addresses(&wire.bcc_recipients),
        text,
        is_text_truncated,
        text_source: text_source.into(),
        web_link: wire.web_link.unwrap_or_default(),
        ..Message::default()
    })
}

pub(crate) fn message_summary(body: &[u8]) -> Option<MessageSummary> {
    summary(&serde_json::from_slice(body).ok()?)
}

pub(crate) fn message_state(body: &[u8]) -> Option<(MessageSummary, Vec<String>)> {
    let message: GraphMessage = serde_json::from_slice(body).ok()?;
    let summary = summary(&message)?;
    let categories = message
        .categories
        .unwrap_or_default()
        .into_iter()
        .map(Option::unwrap_or_default)
        .collect();
    Some((summary, categories))
}

pub(crate) fn attach(mut message: Message, body: &[u8]) -> Option<Message> {
    let envelope: Envelope = serde_json::from_slice(body).ok()?;
    message.is_attachment_list_truncated =
        envelope.value.len() > 50 || envelope.next_link.is_some_and(|link| !link.is_empty());
    message.attachments = envelope
        .value
        .into_iter()
        .take(50)
        .map(|value| {
            let attachment: GraphAttachment = serde_json::from_value(value).ok()?;
            let size_bytes = attachment.size.unwrap_or(0);
            if attachment.id.is_empty() || size_bytes < 0 {
                return None;
            }
            let kind = match attachment.odata_type.as_deref() {
                Some("#microsoft.graph.itemAttachment") => "item",
                Some("#microsoft.graph.referenceAttachment") => "reference",
                _ => "file",
            };
            Some(Attachment {
                id: attachment.id,
                name: attachment.name.unwrap_or_default(),
                content_type: attachment.content_type.unwrap_or_default(),
                size_bytes,
                is_inline: attachment.is_inline.unwrap_or(false),
                kind: kind.into(),
            })
        })
        .collect::<Option<Vec<_>>>()?;
    Some(message)
}

fn summary(wire: &GraphMessage) -> Option<MessageSummary> {
    if !requests::is_id(&wire.id) {
        return None;
    }
    let is_draft = wire.is_draft.unwrap_or(false);
    Some(MessageSummary {
        id: wire.id.clone(),
        conversation_id: wire.conversation_id.clone().unwrap_or_default(),
        internet_message_id: wire.internet_message_id.clone().unwrap_or_default(),
        folder_id: wire.parent_folder_id.clone().unwrap_or_default(),
        subject: first_characters(&wire.subject),
        from: wire.from.as_ref().and_then(address),
        sender: wire.sender.as_ref().and_then(address),
        reply_to: addresses(&wire.reply_to),
        to: addresses(&wire.to_recipients),
        cc: addresses(&wire.cc_recipients),
        received_at: wire
            .received_date_time
            .as_ref()
            .map(|time| time.0.as_str())
            .unwrap_or("0001-01-01T00:00:00Z")
            .into(),
        sent_at: (!is_draft)
            .then(|| wire.sent_date_time.as_ref().map(|time| time.0.clone()))
            .flatten(),
        is_read: wire.is_read.unwrap_or(false),
        is_draft,
        flag_status: wire
            .flag
            .as_ref()
            .and_then(|flag| flag.flag_status.as_deref())
            .filter(|flag| !flag.is_empty())
            .unwrap_or("notFlagged")
            .into(),
        categories: wire
            .categories
            .as_deref()
            .unwrap_or_default()
            .iter()
            .take(25)
            .map(|category| category.clone().unwrap_or_default())
            .collect(),
        importance: wire.importance.clone().unwrap_or_default(),
        has_attachments: wire.has_attachments.unwrap_or(false),
        preview: first_characters(&wire.body_preview),
    })
}

fn first_characters(value: &Option<String>) -> String {
    value
        .as_deref()
        .unwrap_or_default()
        .chars()
        .take(255)
        .collect()
}

fn address(wire: &GraphRecipient) -> Option<EmailAddress> {
    let wire = wire.email_address.as_ref()?;
    let address = wire
        .address
        .as_ref()
        .filter(|address| !address.is_empty())?;
    Some(EmailAddress {
        name: wire.name.clone().unwrap_or_default(),
        address: address.clone(),
    })
}

fn addresses(wire: &Option<Vec<GraphRecipient>>) -> Vec<EmailAddress> {
    wire.as_deref()
        .unwrap_or_default()
        .iter()
        .filter_map(address)
        .take(50)
        .collect()
}

fn extract_html_text(html: &str) -> String {
    let queue = BufferQueue::default();
    queue.push_back(html.into());
    let tokenizer = Tokenizer::new(HtmlText::default(), Default::default());
    let _ = tokenizer.feed(&queue);
    tokenizer.end();
    tokenizer.sink.output.into_inner().trim().into()
}

#[derive(Default)]
struct HtmlText {
    depth: Cell<usize>,
    output: RefCell<String>,
}

impl TokenSink for HtmlText {
    type Handle = ();

    fn process_token(&self, token: Token, _: u64) -> TokenSinkResult<()> {
        match token {
            Token::TagToken(tag) => match (tag.kind, tag.name.as_ref(), tag.self_closing) {
                (html5ever::tokenizer::StartTag, "script" | "style" | "head", false) => {
                    self.depth.set(self.depth.get() + 1);
                    match tag.name.as_ref() {
                        "script" => return TokenSinkResult::RawData(RawKind::ScriptData),
                        "style" => return TokenSinkResult::RawData(RawKind::Rawtext),
                        _ => {}
                    }
                }
                (html5ever::tokenizer::EndTag, "script" | "style" | "head", _) => {
                    self.depth.set(self.depth.get().saturating_sub(1))
                }
                (
                    html5ever::tokenizer::StartTag,
                    "br" | "p" | "div" | "li" | "tr" | "h1" | "h2" | "h3" | "h4" | "blockquote",
                    false,
                ) => self.output.borrow_mut().push('\n'),
                _ => {}
            },
            Token::CharacterTokens(characters) if self.depth.get() == 0 => {
                self.output.borrow_mut().push_str(&characters)
            }
            Token::NullCharacterToken if self.depth.get() == 0 => {
                self.output.borrow_mut().push('\0')
            }
            _ => {}
        }
        TokenSinkResult::Continue
    }
}

pub(crate) struct Draft {
    pub(crate) is_draft: bool,
    pub(crate) message: SentMessage,
    created_at: Option<chrono::DateTime<chrono::FixedOffset>>,
}

pub(crate) fn read_draft(body: &[u8]) -> Option<Draft> {
    draft(serde_json::from_slice(body).ok()?)
}

pub(crate) fn find_draft(body: &[u8]) -> Option<Option<Draft>> {
    let envelope: Envelope = serde_json::from_slice(body).ok()?;
    let mut best: Option<Draft> = None;
    for item in envelope.value.into_iter().take(10) {
        let candidate = draft(serde_json::from_value(item).ok()?)?;
        if best.as_ref().is_none_or(|prior| candidate.precedes(prior)) {
            best = Some(candidate);
        }
    }
    Some(best)
}

fn draft(wire: GraphMessage) -> Option<Draft> {
    if !requests::is_id(&wire.id) {
        return None;
    }
    let recipients = [wire.to_recipients, wire.cc_recipients, wire.bcc_recipients]
        .into_iter()
        .flatten()
        .flatten()
        .filter_map(|recipient| recipient.email_address?.address)
        .filter(|address| !address.is_empty())
        .collect();
    Some(Draft {
        is_draft: wire.is_draft.unwrap_or(false),
        created_at: wire
            .created_date_time
            .as_ref()
            .and_then(|time| requests::parse_time(&time.0)),
        message: SentMessage {
            message_id: wire.id,
            internet_message_id: wire.internet_message_id.unwrap_or_default(),
            conversation_id: wire.conversation_id.unwrap_or_default(),
            subject: wire.subject.unwrap_or_default(),
            recipients,
            ..SentMessage::default()
        },
    })
}

impl Draft {
    pub(crate) fn result(&self, marker: &str, was_already_sent: bool) -> SentMessage {
        SentMessage {
            idempotency_marker: marker.into(),
            was_already_sent,
            ..self.message.clone()
        }
    }

    fn precedes(&self, other: &Self) -> bool {
        if self.is_draft != other.is_draft {
            return !self.is_draft;
        }
        match (self.created_at, other.created_at) {
            (None, _) => false,
            (Some(_), None) => true,
            (Some(left), Some(right)) if left == right => {
                self.message.message_id < other.message.message_id
            }
            (Some(left), Some(right)) => left < right,
        }
    }
}
